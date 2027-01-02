param(
    [int]$RetryInterval = 60,
    [int]$AdCount = 1,
    [int]$MaxRetries = 0, # 0 表示無限重試直到成功或手動 Ctrl+C
    [string]$DiscordWebhookUrl = ""
)

$ErrorActionPreference = "Continue"
Set-Location -Path $PSScriptRoot

function Send-DiscordNotification {
    param([string]$Message)
    if ([string]::IsNullOrWhiteSpace($script:WebhookUrl)) { return }
    try {
        $Body = @{ content = $Message } | ConvertTo-Json -Compress
        Invoke-RestMethod -Uri $script:WebhookUrl -Method Post -ContentType "application/json; charset=utf-8" -Body $Body -TimeoutSec 10 | Out-Null
    } catch {
        Write-Host ">>> （提醒）Discord 通知發送失敗，略過不影響搶機。" -ForegroundColor DarkYellow
    }
}

$TfBin = $null
if (Get-Command terraform -ErrorAction SilentlyContinue) {
    $TfBin = "terraform"
} elseif (Get-Command tofu -ErrorAction SilentlyContinue) {
    $TfBin = "tofu"
} else {
    Write-Error "找不到 terraform 或 tofu 指令，請先安裝 Terraform（例如：winget install HashiCorp.Terraform）或 OpenTofu！"
    exit 1
}

if (-not (Test-Path "terraform.tfvars")) {
    Write-Error "找不到 terraform.tfvars！請先執行：Copy-Item terraform.tfvars.example terraform.tfvars 並填入你的 OCI 與 SSH 資訊。"
    exit 1
}

$script:WebhookUrl = $DiscordWebhookUrl
if ([string]::IsNullOrWhiteSpace($script:WebhookUrl)) {
    $script:WebhookUrl = $env:DISCORD_WEBHOOK_URL
}
if ([string]::IsNullOrWhiteSpace($script:WebhookUrl)) {
    $TfvarsLine = Get-Content "terraform.tfvars" | Where-Object { $_ -match '^\s*discord_webhook_url\s*=\s*"([^"]*)"' } | Select-Object -First 1
    if ($TfvarsLine -and $TfvarsLine -match '^\s*discord_webhook_url\s*=\s*"([^"]*)"') {
        $script:WebhookUrl = $Matches[1]
    }
}
if (-not [string]::IsNullOrWhiteSpace($script:WebhookUrl)) {
    $env:TF_VAR_discord_webhook_url = $script:WebhookUrl
    Write-Host ">>> 已啟用 Discord Webhook 通知，正在發送測試訊息..." -ForegroundColor Cyan
    Send-DiscordNotification "🔔 **已開始監控 Oracle Cloud 搶機！** 搶到主機與 Minecraft 架設完成時都會通知你。"
}

if (-not (Test-Path ".terraform")) {
    Write-Host ">>> 尚未初始化，執行 $TfBin init..." -ForegroundColor Cyan
    & $TfBin init
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

Write-Host ">>> 開始嘗試建立 OCI 主機（工具=$TfBin、AD 輪詢數=$AdCount、重試間隔=${RetryInterval}s）..." -ForegroundColor Cyan
Write-Host ">>> 遇到「Out of host capacity」缺貨將自動重試；遇到驗證或防呆錯誤會立刻停止。" -ForegroundColor Gray

$Attempt = 0
$RetryPattern = "Out of host capacity|OutOfHostCapacity|TooManyRequests|HTTP 429|status code: 429|InternalError|status code: 500|status code: 502|status code: 503"

while ($true) {
    $AdIndex = $Attempt % $AdCount
    $Attempt++
    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

    Write-Host ""
    Write-Host "[$Timestamp] 第 $Attempt 次嘗試（availability_domain_index=$AdIndex）..." -ForegroundColor Yellow

    $Output = & $TfBin apply -auto-approve "-var=availability_domain_index=$AdIndex" 2>&1
    $ExitCode = $LASTEXITCODE
    $Output | Tee-Object -FilePath "tfapply.log"

    if ($ExitCode -eq 0) {
        Write-Host ""
        Write-Host "================================================================" -ForegroundColor Green
        Write-Host " 成功建立 Oracle Cloud Always Free Minecraft 伺服器！" -ForegroundColor Green
        Write-Host "================================================================" -ForegroundColor Green
        & $TfBin output
        $PubIp = (& $TfBin output -raw public_ip 2>$null | Out-String).Trim()
        if ([string]::IsNullOrWhiteSpace($PubIp)) { $PubIp = "請查看 OCI 主控台" }
        Send-DiscordNotification "🎉 **成功搶到 Oracle Cloud 主機！**`n- 伺服器 IP：``$PubIp```n- 正在背景自動安裝 Minecraft（約 3～5 分鐘），架好開服會再通知你！"
        Remove-Item "tfapply.log" -ErrorAction SilentlyContinue
        exit 0
    }

    $Joined = ($Output | Out-String)
    if ($Joined -match $RetryPattern) {
        if ($MaxRetries -gt 0 -and $Attempt -ge $MaxRetries) {
            Write-Error "已達最大重試次數 ($MaxRetries)，停止重試。"
            exit 1
        }
        Write-Host ">>> 目前該區缺貨或遭遇暫時性限制，等待 $RetryInterval 秒後重試（Ctrl+C 可中止）..." -ForegroundColor Cyan
        Start-Sleep -Seconds $RetryInterval
    } else {
        Write-Error ">>> 偵測到非缺貨錯誤（認證、防呆或語法問題），已停止重試！請檢查上方訊息與 tfapply.log。"
        exit $ExitCode
    }
}
