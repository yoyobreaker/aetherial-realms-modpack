output "public_ip" {
  description = "VM 公開 IPv4 位址"
  value       = oci_core_instance.mc_server.public_ip
}

output "minecraft_address" {
  description = "給朋友貼進 Minecraft 多人遊戲的連線位址"
  value       = var.minecraft_port == 25565 ? oci_core_instance.mc_server.public_ip : "${oci_core_instance.mc_server.public_ip}:${var.minecraft_port}"
}

output "voicechat_endpoint" {
  description = "Simple Voice Chat UDP 語音埠"
  value       = "${oci_core_instance.mc_server.public_ip}:${var.voicechat_port} (UDP)"
}

output "ssh_command" {
  description = "SSH 登入伺服器指令"
  value       = "ssh ubuntu@${oci_core_instance.mc_server.public_ip}"
}

output "check_install_progress_command" {
  description = "即時查看首次開機 cloud-init 自動安裝進度的指令"
  value       = "ssh ubuntu@${oci_core_instance.mc_server.public_ip} 'sudo tail -f /var/log/aetherial-cloud-init.log'"
}

output "mc_console_command" {
  description = "安裝完成後進入 Minecraft 伺服器主控台的指令（離開按 Ctrl+B 放開再按 D）"
  value       = "ssh -t ubuntu@${oci_core_instance.mc_server.public_ip} 'mc-console'"
}

output "availability_domain" {
  description = "實際建立 VM 的可用區域（AD）"
  value       = oci_core_instance.mc_server.availability_domain
}

output "image_display_name" {
  description = "實際使用的 Ubuntu 映像名稱"
  value       = try(data.oci_core_images.ubuntu.images[0].display_name, "unknown")
}
