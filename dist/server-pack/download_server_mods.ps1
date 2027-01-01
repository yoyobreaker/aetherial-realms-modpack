# Aetherial Realms v1.2.1 - Windows PowerShell Dedicated Server Setup Script
$ErrorActionPreference = "Stop"
$NeoForgeVersion = "21.1.269"
$InstallerJar = "neoforge-$NeoForgeVersion-installer.jar"
$InstallerUrl = "https://maven.neoforged.net/releases/net/neoforged/neoforge/21.1.269/neoforge-21.1.269-installer.jar"

if (-not (Get-Command java -ErrorAction SilentlyContinue)) {
    throw "請先安裝 Java 21！"
}

if (-not (Test-Path "run.bat")) {
    Write-Host ">>> 下載 NeoForge $NeoForgeVersion 安裝器..."
    Invoke-WebRequest -Uri $InstallerUrl -OutFile $InstallerJar -UserAgent "Antigravity-ModpackBuilder/1.0"
    Write-Host ">>> 安裝 NeoForge 伺服端..."
    & java -jar $InstallerJar --installServer
    Remove-Item $InstallerJar -Force
}

New-Item -ItemType Directory -Force -Path "mods" | Out-Null
$Mods = @(
    @{ Url = "https://cdn.modrinth.com/data/gvQqBUqZ/versions/DDUrRVCA/lithium-neoforge-0.15.4%2Bmc1.21.1.jar"; File = "lithium-neoforge-0.15.4+mc1.21.1.jar"; Sha512 = "2735da2088b88a8bdcd4ad02a2b6fffbfd3925557cefd4fa54b5477dfb9e582ea7f521300c060f57dff1325dd21bff276b7333363ad3371ed6893e3de9eca9cd" },
    @{ Url = "https://cdn.modrinth.com/data/uXXizFIs/versions/x7kQWVju/ferritecore-7.0.3-neoforge.jar"; File = "ferritecore-7.0.3-neoforge.jar"; Sha512 = "19af89a2075bb10a63884fa853ebf84b02c79dc3242430ecdad056fd764fdcde367a7303276b329df01b0736e2ef264c5d80c7dc92c6aebd244f556a230bb417" },
    @{ Url = "https://cdn.modrinth.com/data/nmDcB62a/versions/sKWZJdbL/modernfix-neoforge-5.29.2%2Bmc1.21.1.jar"; File = "modernfix-neoforge-5.29.2+mc1.21.1.jar"; Sha512 = "5772379ce63ce857cde1ae6d3d37cb4630604193a660d7f49e2e1bb9e01d4fe70e3233bf9c091a7aa65a747c55cc58b479748fd068723cfe6336e5ad12bd86f1" },
    @{ Url = "https://cdn.modrinth.com/data/Ps1zyz6x/versions/j10HNoNf/ScalableLux-0.1.0.1%2Bneoforge.1cb1e91-all.jar"; File = "ScalableLux-0.1.0.1+neoforge.1cb1e91-all.jar"; Sha512 = "9378b6a70eca81b018121c01a1467c16245ee3f0bb3cfeece6e9045508ae18834256aed4a72d045df9fc3feca94f006518788260e47094173fa64c39d8450223" },
    @{ Url = "https://cdn.modrinth.com/data/Wnxd13zP/versions/jo7lDoK4/Clumps-neoforge-1.21.1-19.0.0.1.jar"; File = "Clumps-neoforge-1.21.1-19.0.0.1.jar"; Sha512 = "314d8d8e640d73041f27e0f3f2cad7aad8b4c77dbd7fb31700ef7760362261f77085eed5289555c725d99c3f47a114e7290cd608f39c9f0f12ef74958463bdcc" },
    @{ Url = "https://cdn.modrinth.com/data/JkxWVYwU/versions/SUeOFygw/krypton_fnp-neoforge-1.21.1-0.2.28.1-1.21.1.jar"; File = "krypton_fnp-neoforge-1.21.1-0.2.28.1-1.21.1.jar"; Sha512 = "72892ac3bee596d30ee5e5d64d78c3da237c3e30c913c58cfadc3fad555c0140e4d04db5ce537805d991e111deeb03c23eea0d10e385ad1b7502b674102cac74" },
    @{ Url = "https://cdn.modrinth.com/data/fALzjamp/versions/LuFhm4eU/Chunky-NeoForge-1.4.23.jar"; File = "Chunky-NeoForge-1.4.23.jar"; Sha512 = "2db769dd723f243a21e1881e7c9f825e9c193da6f2bed454b70cb6fa9e51c57f63fdcf017c0657bbd26f7bba30815413e27c74d3c7be0783390a96ee9baa4bf7" },
    @{ Url = "https://cdn.modrinth.com/data/l6YH9Als/versions/v5qtqRQi/spark-1.10.124-neoforge.jar"; File = "spark-1.10.124-neoforge.jar"; Sha512 = "f86ce34f2759c69df82578c397ff55b666c84626229a98f598458b960c21b38c95d6bfef4772af7f963c4f4868e5e2d9aef6b99c1d51bab55bf45e0e6e6b5ed4" },
    @{ Url = "https://cdn.modrinth.com/data/9eGKb6K1/versions/2s7zUspF/voicechat-neoforge-1.21.1-2.6.22.jar"; File = "voicechat-neoforge-1.21.1-2.6.22.jar"; Sha512 = "309e3b18e299b2bccf9128dbb05c2603a9860f7cd68858d23f8fdb8265ea85ec7fb1655c95b87c0a9522ae1fd6380b26e4a4c31207f9c7af80870fcc6207abad" },
    @{ Url = "https://cdn.modrinth.com/data/EltpO5cN/versions/ptToQiRD/lootr-neoforge-1.21.1-1.11.38.128.jar"; File = "lootr-neoforge-1.21.1-1.11.38.128.jar"; Sha512 = "6e40c6f6fa3e8a82ad018a8bfe39b79b3117d6567d6dd8205780d823dd8af1785d4a5a85137a620c12a37af8fd666d60f4fb27d71717ece44171f62fab97dbc1" },
    @{ Url = "https://cdn.modrinth.com/data/gF3BGWvG/versions/ZekDWLzZ/open-parties-and-claims-neoforge-1.21.1-0.34.1.jar"; File = "open-parties-and-claims-neoforge-1.21.1-0.34.1.jar"; Sha512 = "cb43838600b6dd2532ae6ca989aa78e698ba838103e39f38dd9a26b805b52a30c15b13c60206861c3b335bdc35edd37ea7d2d7fe98dc829e277534883abe126f" },
    @{ Url = "https://cdn.modrinth.com/data/LOpKHB2A/versions/EpHwPiaA/waystones-neoforge-1.21.1-21.1.48.jar"; File = "waystones-neoforge-1.21.1-21.1.48.jar"; Sha512 = "470a7141d90b55fe0cb615ecec2f8d39b503cbd8a9203f6f9e906dca3ffdc1fbf98a0662440658af012829a4dcf36f0b412c102e3bddcd61366a2ed8efcd78f0" },
    @{ Url = "https://cdn.modrinth.com/data/WrpuIfhw/versions/SElnDbg1/corpse-neoforge-1.21.1-1.1.22.jar"; File = "corpse-neoforge-1.21.1-1.1.22.jar"; Sha512 = "22261271a46bdbbf8b27bf34304abe69561612d5c3b56947170910948426566b812b3f72153880b64a223fff5858b5ae1e8290d46deb9271ecf6dc88b0ba3f9b" },
    @{ Url = "https://cdn.modrinth.com/data/lo90fZoB/versions/DYaRmc9w/heracles-neoforge-1.21.1-2.0.3.jar"; File = "heracles-neoforge-1.21.1-2.0.3.jar"; Sha512 = "169520d794a26ed2b6cde03bcb50de0c20bb5a3464ae5c3ac36ca789edea65e26ec1e923cbfffaad9ebe4657a85ae876a3297d882b4376da3b42d212d32aff6d" },
    @{ Url = "https://cdn.modrinth.com/data/QQXAdCzh/versions/8rKASRVH/Ping-Wheel-1.13.1-neoforge-1.21.1.jar"; File = "Ping-Wheel-1.13.1-neoforge-1.21.1.jar"; Sha512 = "79a819fdb532ce9a8a256431a6deec8d61737fd08dfea16847b78dd17d5775165848e3d08dbd26fa45e07ec0f92e42a858ca85ecca2bebc2c2314a20db0f461d" },
    @{ Url = "https://cdn.modrinth.com/data/nPZr02ET/versions/O09BGtgh/netherportalfix-neoforge-1.21.1-21.1.1.jar"; File = "netherportalfix-neoforge-1.21.1-21.1.1.jar"; Sha512 = "be26c53b4e7aa9dc27b05fe4cafdd120a3d1356410b35d25381d473bd9a7aa19ce6cec1bb982fda842f2a663d15dec5d12248b50141f9479a5e9ec33ed2ab3f7" },
    @{ Url = "https://cdn.modrinth.com/data/4Ywm3d1c/versions/ieURGaWl/simple-warp-tpa-home-back-neoforge-1.3-1.21.1.jar"; File = "simple-warp-tpa-home-back-neoforge-1.3-1.21.1.jar"; Sha512 = "b6ea315d129437c91ca535a7303f257ac33625328a2cc30290d67015673d8dfe4efdfcf35d0043f67ddef9d4657a70f49294ea2ad737a44d97e7c7515dcb9492" },
    @{ Url = "https://cdn.modrinth.com/data/8oi3bsk5/versions/IY93YaEe/Terralith_1.21.1_v2.6.2_Neoforge.jar"; File = "Terralith_1.21.1_v2.6.2_Neoforge.jar"; Sha512 = "35298f1682567f63dc16658b04cee5498b30819f1c05f9712b4480d7f5eb17059db3b13ab14f81a05fe257149d11ced2cce2030d3727c1747edd8657c53e2a85" },
    @{ Url = "https://cdn.modrinth.com/data/LPjGiSO4/versions/3fv8O3xX/Nullscape_1.21.x_v1.2.14.jar"; File = "Nullscape_1.21.x_v1.2.14.jar"; Sha512 = "b35a9dfdc7180ca851aea378ee4687e18b3aae717c16870a7762afc67dc0c77598fb2c4a62cb12d6ed0eacf7c9166520e0a3e7dce20da09817065d27e62c8b44" },
    @{ Url = "https://cdn.modrinth.com/data/tpehi7ww/versions/BYUUUeZA/dungeons-and-taverns-v4.4.4.jar"; File = "dungeons-and-taverns-v4.4.4.jar"; Sha512 = "83069dc336bcc212059f753923373d9522aa5953bf4b4fe2a8cfa666b4e28d2d017daa66c4b35e315c3be8d1ad60c2872879dd47cc1f47665ebbfd102da76976" },
    @{ Url = "https://cdn.modrinth.com/data/8DfbfASn/versions/XIRJSFQ0/DungeonsArise-1.21.1-2.1.68-release.jar"; File = "DungeonsArise-1.21.1-2.1.68-release.jar"; Sha512 = "cf87e06c8a49c9147fac2cf4d218d0e0eb56bb75819ab85f84ed7ae775bb3e259e2ebd5c423696d4d9026f6a69698babf5e7c82c74e480fbbf107359ef30a97e" },
    @{ Url = "https://cdn.modrinth.com/data/o1C1Dkj5/versions/D6aZn0Em/YungsBetterDungeons-1.21.1-NeoForge-5.1.4.jar"; File = "YungsBetterDungeons-1.21.1-NeoForge-5.1.4.jar"; Sha512 = "40513bacd13fa9860abcab507b1fc09dc51649af4b615ce466e0ec361557f02d35e6e44bea1cc17cb4120805f862aad01394eb185f46611e7be63dfd97f272df" },
    @{ Url = "https://cdn.modrinth.com/data/kidLKymU/versions/8U0dIfSM/YungsBetterStrongholds-1.21.1-NeoForge-5.1.3.jar"; File = "YungsBetterStrongholds-1.21.1-NeoForge-5.1.3.jar"; Sha512 = "385d67e07f2c67af5ea387d92d92949d8f671e8f99204457b6396dbe987ac3b14c2bff765df5fcbaa68016604f82a1fc6ec5a69c012ca22ad088d1a7c9bc135d" },
    @{ Url = "https://cdn.modrinth.com/data/HjmxVlSr/versions/Go3nbneL/YungsBetterMineshafts-1.21.1-NeoForge-5.1.1.jar"; File = "YungsBetterMineshafts-1.21.1-NeoForge-5.1.1.jar"; Sha512 = "8b01b386f53feeaa55f0c62697578b82e00501e45e428b2a68df6bda34efb6a4b3b4e3582abf13fe767ebcb61aef9368186f53c03999958bef38f31c41a7f8b2" },
    @{ Url = "https://cdn.modrinth.com/data/Z2mXHnxP/versions/iopJiJQp/YungsBetterNetherFortresses-1.21.1-NeoForge-3.1.5.jar"; File = "YungsBetterNetherFortresses-1.21.1-NeoForge-3.1.5.jar"; Sha512 = "18b461298d3df1215fa3b4d2c0cb2ef1c7ed76701d8a0bb140277b21923e31abd939f0fd9b400c5bd676d739f1cda31c43b4dc753f9187251542223f3424d336" },
    @{ Url = "https://cdn.modrinth.com/data/2BwBOmBQ/versions/I52NZ1qK/YungsBetterEndIsland-1.21.1-NeoForge-3.1.2.jar"; File = "YungsBetterEndIsland-1.21.1-NeoForge-3.1.2.jar"; Sha512 = "02923a1a97eb81ec13d69bdc6b7e8b36dfb9e6f1a98adfcf103707ec3afde35831ccd4b210e9b3a9c7662541c38ea593a3d94c12171b4072ea7feafa75c95f96" },
    @{ Url = "https://cdn.modrinth.com/data/HSfsxuTo/versions/oyrAnNG8/Explorify%20v1.6.6.mod.jar"; File = "Explorify v1.6.6.mod.jar"; Sha512 = "d4368c83b493c6fcf9b489cd91b4d1e468d695d099d9df3845a6fcee07ef58dc35074557d0108627b98c9941b1e6a6c0bcdbbcd121e8915514a21b91e9d38530" },
    @{ Url = "https://cdn.modrinth.com/data/YhmgMVyu/versions/K5X5qMwG/aether-1.21.1-1.5.10-neoforge.jar"; File = "aether-1.21.1-1.5.10-neoforge.jar"; Sha512 = "4b004daed6d09362646e204f068dee28e80523e705e862778036c492775672071ca9cc95f9574a842f34d2e058b46138c6154c6a2f251dcdad7a8803907dad46" },
    @{ Url = "https://cdn.modrinth.com/data/fnAffV0n/versions/TuD0Zvi3/deeperdarker-neoforge-1.21.1-1.4.1.jar"; File = "deeperdarker-neoforge-1.21.1-1.4.1.jar"; Sha512 = "38d8d87878f39a063feb029db17702bedadf7554233ae56db6018c21225b6dff4d4cc31f4b0995254fd488e2a687f3b15bf9647c59dd42b9032791d34316ed0c" },
    @{ Url = "https://cdn.modrinth.com/data/46KJle7n/versions/PsPYpoCC/L_Ender%27s%20Cataclysm%201.21.1-3.33.jar"; File = "L_Ender's Cataclysm 1.21.1-3.33.jar"; Sha512 = "289f6e8364a6e432f34803a47cff8381899a1df0fdc675170323b43fd1c09579b1320d8b4e0de5df65c609b738d450c13c89e240d6d79f607888da26b7724947" },
    @{ Url = "https://cdn.modrinth.com/data/BFbX9xcm/versions/xgAXTl17/mowziesmobs-1.21.1-1.8.2.jar"; File = "mowziesmobs-1.21.1-1.8.2.jar"; Sha512 = "ab10d2f759df613d5094bac26c5a8bbe144786699018f7e4ae027fc4a86632aa7f96206f2c8be9970338eadef42539614a19b41d0d70b6216c3ed1c4c4421f0a" },
    @{ Url = "https://cdn.modrinth.com/data/k23mNPhZ/versions/lKu7coya/aquamirae-neoforge-1.21.1-7.2.13.jar"; File = "aquamirae-neoforge-1.21.1-7.2.13.jar"; Sha512 = "90fe46c41a0f44b1cdc64cf59e4000b7e20af3edbde8695b5c1350fe044123f02f6ba1f2b50f435bd1e12c5587a21be3cf77f078060a2029a943f8da6d9f9395" },
    @{ Url = "https://cdn.modrinth.com/data/derP0ten/versions/dauEcrnZ/MutantMonsters-v21.1.1-1.21.1-NeoForge.jar"; File = "MutantMonsters-v21.1.1-1.21.1-NeoForge.jar"; Sha512 = "4d969c457a01e49a242ebc03112031bd338be08fc4ab36540b222b0a64e72a778a6534ad2be7c5cf72a5a74e1ce58e66e2999957f68c189c868dbc48bef44708" },
    @{ Url = "https://cdn.modrinth.com/data/5sy6g3kz/versions/VhIOvcXP/bettercombat-neoforge-2.4.0%2B1.21.1.jar"; File = "bettercombat-neoforge-2.4.0+1.21.1.jar"; Sha512 = "db24730a42ae7e2dd546ee031d2f5e0dd6f9896418417a529fa21a44121761ebb29c8b8299db8f20500f7497f7b60a7d793b66c93abf37a8ea0aa3edafd80eb6" },
    @{ Url = "https://cdn.modrinth.com/data/bK3Ubu9p/versions/nS0Yahr5/simplyswords-neoforge-1.70.2-1.21.1.jar"; File = "simplyswords-neoforge-1.70.2-1.21.1.jar"; Sha512 = "9a231c0068318e7f62e3d5dfd81660b3f8efdcae9bcf83cfc3637c897fed29aac1941ef8007e8b29f0badfdce0c8047cfb73cd1ea486f25c69197384adfc8dcd" },
    @{ Url = "https://cdn.modrinth.com/data/P0Mu4wcQ/versions/lMfuK0o7/artifacts-neoforge-13.2.5.jar"; File = "artifacts-neoforge-13.2.5.jar"; Sha512 = "9079bc8a22c237881b22b38027bbab2a8a2e685a1f49c1e1e0e5796f3e0a5509a130d73753c7b2980f12e4f00845f8e8c967ee969f1eadcd52139c2780afe09d" },
    @{ Url = "https://cdn.modrinth.com/data/s4OWxYQQ/versions/ZRR0xe46/irons_spellbooks-1.21.1-3.16.5.jar"; File = "irons_spellbooks-1.21.1-3.16.5.jar"; Sha512 = "fc8eb198ee072765719ad520a45324ebc35df22b6323d689ae814a033953dd7ed378da713605fc698ac2962cead56f58f3bf5d0e1f0e86604c6fa429fdb7ffec" },
    @{ Url = "https://cdn.modrinth.com/data/TKB6INcv/versions/QdnXYimH/ars_nouveau-1.21.1-5.14.0.jar"; File = "ars_nouveau-1.21.1-5.14.0.jar"; Sha512 = "b0b378a1178cd339f0278cce2352a950300738510efb3070b9c91cd3df420948fd35f7c6a0dfec5937cb1f39680bf744b1936928054e130cb99ec670c73bf62a" },
    @{ Url = "https://cdn.modrinth.com/data/LNytGWDc/versions/UjX6dr61/create-1.21.1-6.0.10.jar"; File = "create-1.21.1-6.0.10.jar"; Sha512 = "11cc8fc049d2f67f6548c7abfada6b82a3adb5c7ca410a742de04bbca76e03862c518721b88d806f6e6d768a4d68531fdb903a85859b25d1484d550cc7bafd4b" },
    @{ Url = "https://cdn.modrinth.com/data/JWGBpFUP/versions/qUpvzZ83/create-enchantment-industry-2.4.2.jar"; File = "create-enchantment-industry-2.4.2.jar"; Sha512 = "16bd3dcd82159d6793bd9cc24dcb911b90e838c67f781581afea8c6af21f53106ac54de7f2dffe1a8576cf8908e68658538a1c76d3c44691109a24bc60460436" },
    @{ Url = "https://cdn.modrinth.com/data/UbFnAd4l/versions/sCwiqLqq/create_jetpack-forge-5.2.1.jar"; File = "create_jetpack-forge-5.2.1.jar"; Sha512 = "dd9856cf9f84d58174bcdb097f405a107d86d0947ab3d67f090994ed3a4939cc9d52bab0f56f988cd290b1e8f68d534c3e9155e33a1d67983d80923f3b67f4f3" },
    @{ Url = "https://cdn.modrinth.com/data/TyCTlI4b/versions/kjwyZxEq/sophisticatedbackpacks-1.21.1-3.26.30.2330.jar"; File = "sophisticatedbackpacks-1.21.1-3.26.30.2330.jar"; Sha512 = "6c29f8d9eaa7206a6c6df8c88cb800f6e6e2210678138e356504f7ba0398477ca92ccdfee4aa29c2d24a63f65db8a8c9a8cc159c346de559e509e95580da0d4a" },
    @{ Url = "https://cdn.modrinth.com/data/hMlaZH8f/versions/IKReDVIF/sophisticatedstorage-1.21.1-1.6.33.2311.jar"; File = "sophisticatedstorage-1.21.1-1.6.33.2311.jar"; Sha512 = "d8f0abcee6079e44077c8ff2d9f06833e17177b193575da8c2fb21c51caf63982dbed2668d9beaebd4653d806f3d6fa27b50cd8c530b20d8f71cf265ac0d052b" },
    @{ Url = "https://cdn.modrinth.com/data/XZNI4Cpy/versions/WQAMoIMC/toms_storage-1.21-2.4.2.jar"; File = "toms_storage-1.21-2.4.2.jar"; Sha512 = "53db61b4486616b3a78dfff83b58f9424dd9bf525ea3db4e444ff0403fb70aa9ab7fc097dff2f49665e480bce936b32be76b3051a5aff217898b2b94d846d30b" },
    @{ Url = "https://cdn.modrinth.com/data/R2OftAxM/versions/xd71usVs/FarmersDelight-1.21.1-1.3.5.jar"; File = "FarmersDelight-1.21.1-1.3.5.jar"; Sha512 = "1568aafb0bd6ae61ef73174d1596b67910d70e03c32f0fd57fb3427952b6d25c877b4e49726621f79fca4843d2f651c8b811a4f87bf87b352192c7f8881f2c0d" },
    @{ Url = "https://cdn.modrinth.com/data/u6dRKJwZ/versions/Eynzc0hl/jei-1.21.1-neoforge-19.76.1.484.jar"; File = "jei-1.21.1-neoforge-19.76.1.484.jar"; Sha512 = "ba1534370217b888f4cec4381139029745ff99339fe8b0a787c10d9aa1544d178fa621766a26b01a4ea6503a249e1a3ae20275de5787aa107dff4ac007d9a9e8" },
    @{ Url = "https://cdn.modrinth.com/data/nvQzSEkH/versions/eYz2YBGT/Jade-1.21.1-NeoForge-15.10.6.jar"; File = "Jade-1.21.1-NeoForge-15.10.6.jar"; Sha512 = "dad9755dce8d85d914fc4df2baa0211f13e5839a71c1925fdd01f69081a95e30a2934e6273f8b01f0169adebe7a9dae57a8d904de0c4cb36dc17369bb474f0f2" },
    @{ Url = "https://cdn.modrinth.com/data/xuDOzCLy/versions/O3F6Dkle/JadeAddons-1.21.1-NeoForge-6.1.2.jar"; File = "JadeAddons-1.21.1-NeoForge-6.1.2.jar"; Sha512 = "7fc0f413a73e11af6463cc246d9390e0cbe14ff46d0778d9893be59bb1dbbf300a745cc50731412ab4a940f7fe06e5433fa61a423a38ff64b6c6742c5ee62c7b" },
    @{ Url = "https://cdn.modrinth.com/data/EsAfCjCV/versions/uAKA6Laj/appleskin-neoforge-mc1.21-3.0.9.jar"; File = "appleskin-neoforge-mc1.21-3.0.9.jar"; Sha512 = "f4ea46273e407334b63e262e2555c9a8204f7b5e60f23f272fbaa83ad9e88800e0ee186aca840710df2dbe0a18b37758695fef2ae1a902c10b3706e3de772937" },
    @{ Url = "https://cdn.modrinth.com/data/1bokaNcj/versions/irjR7dHk/xaerominimap-neoforge-1.21.1-26.6.0.jar"; File = "xaerominimap-neoforge-1.21.1-26.6.0.jar"; Sha512 = "d56b93ddb921285624b491d6a85aba23748bec9974867399c881c257eb25a746df92a735473adf3a6875e0928a56ff78245d5238eb9207b0e45c3fec20c896dc" },
    @{ Url = "https://cdn.modrinth.com/data/NcUtCpym/versions/SnQ4SoDe/xaeroworldmap-neoforge-1.21.1-1.47.0.jar"; File = "xaeroworldmap-neoforge-1.21.1-1.47.0.jar"; Sha512 = "4d2d78bc85afa002f682ef344b7284cf1baa4903cc5a11cd1d7bd260ac63952580ae717bab47079540ead633cdd5d8e4fdf230dc99a68bcb7a269500e7dada13" },
    @{ Url = "https://cdn.modrinth.com/data/fPetb5Kh/versions/nFniEtJV/NaturesCompass-1.21.1-3.4.0-neoforge.jar"; File = "NaturesCompass-1.21.1-3.4.0-neoforge.jar"; Sha512 = "5314b536bcb9a594a9cf2bbd46c82468d17e1559bd6c00da9d91e96c0814f50416799a011705f0d184bd731dac3f03dec009c76fea3d02b3556a6013f9649014" },
    @{ Url = "https://cdn.modrinth.com/data/RV1qfVQ8/versions/hIJ2Ev1Q/ExplorersCompass-1.21.1-3.4.0-neoforge.jar"; File = "ExplorersCompass-1.21.1-3.4.0-neoforge.jar"; Sha512 = "a1b2e385aaacb547763441fc23e9a33a0b1d67bd32094cd605ded3fbdd1c7a0e5fc4520fdfa090c29d2d3384b685e3ead91b32d20030e45632c94145ee3ec668" },
    @{ Url = "https://cdn.modrinth.com/data/tagwiZkJ/versions/VEburL70/polymorph-neoforge-1.1.0%2B1.21.1.jar"; File = "polymorph-neoforge-1.1.0+1.21.1.jar"; Sha512 = "37358e19d8f251b7d435ea5198eded7b1361e90d5728e11fcb15aeb55786f4ee10fd8fecd14b11f34a99bd92aea01a9977c0dbc46ab6bb07af61a6c89455b6ff" },
    @{ Url = "https://cdn.modrinth.com/data/joEfVgkn/versions/2Zp8DMwR/carryon-neoforge-1.21.1-2.2.8.jar"; File = "carryon-neoforge-1.21.1-2.2.8.jar"; Sha512 = "c1a5915bdf3f15ebfd51bbf501fc76a5c95508d72557f7ae0cb85af2a63cf35f1b8f7844a705f02c29d86a1b2682b5ef3aae1f32e59194edcae52ea40ed402fe" },
    @{ Url = "https://cdn.modrinth.com/data/vRYk0bv7/versions/HY8Ybozd/trashslot-neoforge-1.21.1-21.1.11.jar"; File = "trashslot-neoforge-1.21.1-21.1.11.jar"; Sha512 = "4d3b7e5a103829d4cc5adafa18e05071f59ed1eb16ef198890b615e000aaa2d8447f9651a60c981886cbeb137c96abace32e235527f9d818b06ff7ae473d9cd2" },
    @{ Url = "https://cdn.modrinth.com/data/DMu0oBKf/versions/IhkQpEve/craftingtweaks-neoforge-1.21.1-21.1.11.jar"; File = "craftingtweaks-neoforge-1.21.1-21.1.11.jar"; Sha512 = "e1869211c2e037bdaadbe9b9f592d4ccfb7ab94d7ba6803629d6525945edc05db973db6bd7568f2af4550ae4616ae6cbb832e1684412ba439d37f523b564d9a7" },
    @{ Url = "https://cdn.modrinth.com/data/Fb4jn8m6/versions/wxGXaJMA/FallingTree-1.21.1-1.21.1.11.jar"; File = "FallingTree-1.21.1-1.21.1.11.jar"; Sha512 = "21876b270ca40e3ad6168423f2aba04460f590be191c5558d53e4f542993efa6070589029cb3218557309b096cd920e4da65e53f19687b86c638ec6c342d83e5" },
    @{ Url = "https://cdn.modrinth.com/data/Cnejf5xM/versions/HyE2GtVg/rightclickharvest-neoforge-4.7.2-1.21.1.jar"; File = "rightclickharvest-neoforge-4.7.2-1.21.1.jar"; Sha512 = "3179d1677baef40328ad3c46be047b6e00a0b3f8cb0a2ea3fd398642ad37d58b985b58463a5ef9cb90a26c76a1ac4dcf2707e05ac55baa1f332a208fa29ca632" },
    @{ Url = "https://cdn.modrinth.com/data/AVq17PqV/versions/kAbmpvF3/LeavesBeGone-v21.1.1-1.21.1-NeoForge.jar"; File = "LeavesBeGone-v21.1.1-1.21.1-NeoForge.jar"; Sha512 = "4a9103e5c4e8da84a596c9ef70fa4a6a6ef740798d34bda8a707e5ec3ea12e0bcdc57937090b9eb30e2d5221f4033f530d86a250c8e684654728e23f0483d96d" },
    @{ Url = "https://cdn.modrinth.com/data/OZBR5JT5/versions/fSQSKhdF/EasyAnvils-v21.1.0-1.21.1-NeoForge.jar"; File = "EasyAnvils-v21.1.0-1.21.1-NeoForge.jar"; Sha512 = "366eed1f4831e4044566833e07e5f6201ef1d178d0b30938b8a8a34bcac08c904c95ca0afe87bd55ea06b87cce85ee70c95d0cddd0ae053b1302d288252fe98f" },
    @{ Url = "https://cdn.modrinth.com/data/9hx3AbJM/versions/MxbfrOEv/EasyMagic-v21.1.4-1.21.1-NeoForge.jar"; File = "EasyMagic-v21.1.4-1.21.1-NeoForge.jar"; Sha512 = "30c7383c0f3b6d767652fa58c3b4e4ee7169c28f1e7653493db1cd62289447cd0698967453c4fa09dc1327b322e7c7ad8476d24a557ac0cb521d08e8ab5fc8da" },
    @{ Url = "https://cdn.modrinth.com/data/kfqD1JRw/versions/3646RfLS/VisualWorkbench-v21.1.2-1.21.1-NeoForge.jar"; File = "VisualWorkbench-v21.1.2-1.21.1-NeoForge.jar"; Sha512 = "3737a436143acc1c6f80d0633371dafb4e24026d585bf5afa80421e1d1d6bbd2243d040c43a70d6796377227c0762d058c27c2b16a3fb20d0c2602bd04ae2038" },
    @{ Url = "https://cdn.modrinth.com/data/8pcjMDgj/versions/iAzPpBdI/TradingPost-v21.1.1-1.21.1-NeoForge.jar"; File = "TradingPost-v21.1.1-1.21.1-NeoForge.jar"; Sha512 = "6178ad0c025674ac204e95e14efd9c320f4148b248a5284eab724a83bb75471ff147ea4bc18956441bcc6f4e10a105624390a2503c59dbe17179ec0b7d240754" },
    @{ Url = "https://cdn.modrinth.com/data/2M01OLQq/versions/IuqNIoAi/shulkerboxtooltip-neoforge-5.1.9%2B1.21.1.jar"; File = "shulkerboxtooltip-neoforge-5.1.9+1.21.1.jar"; Sha512 = "805e4566c63d240d9ec01fa0b785e1b6d5be323db9476a041b96cb026e19496f00d5a14d3a94ce999884e44bc5cd7e725ece6f13f7d5952acc274ffb1fc183ab" },
    @{ Url = "https://cdn.modrinth.com/data/Boon8xwi/versions/B2gBjJSj/inventoryessentials-neoforge-1.21.1-21.1.20.jar"; File = "inventoryessentials-neoforge-1.21.1-21.1.20.jar"; Sha512 = "70687fe3abd640cd6f9145e107b58b1b11a94c2cbb67cd8e5aa9a924b33e9532fe8bd6a47026250d65f379c89202a67eb32ab74105cc717b70871a0481925a9c" },
    @{ Url = "https://cdn.modrinth.com/data/AnpW69o3/versions/IYlI91dy/xptome-1.21.1-2.4.jar"; File = "xptome-1.21.1-2.4.jar"; Sha512 = "9fd9f627dc8399fca1a1245419819929e5890a61f4db834e30a6f7a9be6381e4c5df19e8f8d6886767fec1ee636073ea03fe0bbf5a5fefff9846512eabee8aa3" },
    @{ Url = "https://cdn.modrinth.com/data/lhGA9TYQ/versions/xGfBrBzj/architectury-13.0.12-neoforge.jar"; File = "architectury-13.0.12-neoforge.jar"; Sha512 = "286127f99708d1e2723e1dcc9104ebcab258f04db92040fc2394e5b7faf36d731ef3b84e592d94ec0d0f7f899eca84f806b1e012223da4894d4d8af5030ffe0f" },
    @{ Url = "https://cdn.modrinth.com/data/MBAkmtvl/versions/b9HO7oBA/balm-neoforge-1.21.1-21.0.68.jar"; File = "balm-neoforge-1.21.1-21.0.68.jar"; Sha512 = "a581c766b6a286e8534f7a5a18d12850e24f7665daa4a74c39bfb44c44cc93ba2b1e6f8ee3ef621040fde4436f17ab15a43741668eeee8f1b4774e0a99a0c760" },
    @{ Url = "https://cdn.modrinth.com/data/9s6osm5g/versions/hKRoaPL6/cloth-config-15.0.166-neoforge.jar"; File = "cloth-config-15.0.166-neoforge.jar"; Sha512 = "4060291c22073df88e5f79e5f458dc9f3b98ac70d4ea4f13f18bf774a8b18edba7e4c2cb7d9a6ecde28e688164fac9d4e61296f1fc1df28ac80576337392e1ac" },
    @{ Url = "https://cdn.modrinth.com/data/dzb1a5WV/versions/U3tvQkHl/CreateDragonsPlus-1.11.10.jar"; File = "CreateDragonsPlus-1.11.10.jar"; Sha512 = "a45688d4b94800c0627bcc895ec61f7eef9cdb1e78c6b946d703ed8d50164742ac9e06de4d05e51c8ce61c0b0ab20bb3205dc8230f27993335e6cde212000ab2" },
    @{ Url = "https://cdn.modrinth.com/data/vvuO3ImH/versions/8lywiRts/curios-neoforge-9.6.1%2B1.21.1.jar"; File = "curios-neoforge-9.6.1+1.21.1.jar"; Sha512 = "da2b98fac6c9c01cddbc37e35392f9ba4ef430b580549297bfbff2f04632d31b63da66f5db281e28bc7828f7a0f31672c0a71008ac8f2f530fe43e78ae0c4bc0" },
    @{ Url = "https://cdn.modrinth.com/data/49C5QgTK/versions/7eF6sqOL/fragmentum-5.6.0%2B1.21.1-neoforge.jar"; File = "fragmentum-5.6.0+1.21.1-neoforge.jar"; Sha512 = "08705dad6f71a55b6d87dc16894c8400b7c7a8435cd12cd91581360c49d9657ef2b65f67d65380147d6312ed03ce8875c91f70d06caafe4fd7879c9d6d0d29d6" },
    @{ Url = "https://cdn.modrinth.com/data/hYykXjDp/versions/jRuOkBAG/fzzy_config-0.7.7%2Bfix1%2B1.21%2Bneoforge.jar"; File = "fzzy_config-0.7.7+fix1+1.21+neoforge.jar"; Sha512 = "7ea074ac2bee3471a213ed6e55d3beafded16631ea517ecbc6711324f6af82b697c9d391aaadcefff67eda13d5dcc2bfb5011373c73a7015761060b6d89cf15c" },
    @{ Url = "https://cdn.modrinth.com/data/8BmcQJ2H/versions/k7D9pAsm/geckolib-neoforge-1.21.1-4.9.6.jar"; File = "geckolib-neoforge-1.21.1-4.9.6.jar"; Sha512 = "71c0a40068fcaeae30d22aae098de107a50d3584aac38f38e0479bd299e7bc1529c8bbdcf1176a7b92ed95fb841e636f07afeb41ab205a5e9ee857231409cf33" },
    @{ Url = "https://cdn.modrinth.com/data/9nfaJPtX/versions/pocbypzL/irons_lib-1.21.1-2.5.1.jar"; File = "irons_lib-1.21.1-2.5.1.jar"; Sha512 = "c656ba622baf6788ec9376ef30291946b0b1aaa8d205e1b537b24e57124db4c0ae7c276e53ed09df643a65e7e840c7f1052b1f05ac88cfff4f27cad9391e2723" },
    @{ Url = "https://cdn.modrinth.com/data/IYY9Siz8/versions/n6UM6TcS/jamlib-neoforge-1.3.6%2B1.21.1.jar"; File = "jamlib-neoforge-1.3.6+1.21.1.jar"; Sha512 = "c544322a31b5f3fe045cf80eb39e6bd59f91f209a0e510731daa0a6403a273f582769bb26277ef767b4c1ca6438316959d31a6a08e5aa4b1b5a9184a370e5135" },
    @{ Url = "https://cdn.modrinth.com/data/ordsPcFz/versions/v0NdfFtE/kotlinforforge-5.14.0-all.jar"; File = "kotlinforforge-5.14.0-all.jar"; Sha512 = "d57d343ec737e4f2eef21a5e06a946b68c5694db4bc379f39e241a153ef134bb1d40c5871a0ba5e6379cde9dc8b5993945092807503fd22a21c9c3036c47f913" },
    @{ Url = "https://cdn.modrinth.com/data/FoVacERa/versions/fTRMVgyZ/lionfishapi-3.1.jar"; File = "lionfishapi-3.1.jar"; Sha512 = "fdd90f19d0424c3a837111291d6ac1547d62cbcedd43b74d3a8946912f9c5212a5ea239a6969eccf678289bcb77cbb9a937db01fdaf60e57826f9a99893d19cb" },
    @{ Url = "https://cdn.modrinth.com/data/XaDC71GB/versions/cZu4cHY3/lithostitched-1.8.1-neoforge-21.1.jar"; File = "lithostitched-1.8.1-neoforge-21.1.jar"; Sha512 = "6c02b8b269269d5aa84cb03bf824a1b5d52838e806c2fec8727eb4049925592dac9bb65c996858751fbb722f22ac59c4be09860e1f01e8f7b97c95be3faf7a57" },
    @{ Url = "https://cdn.modrinth.com/data/7tEfOcA7/versions/SRjy4ICI/mezz_config-1.21.1-neoforge-0.7.6-standalone.jar"; File = "mezz_config-1.21.1-neoforge-0.7.6-standalone.jar"; Sha512 = "66c19ab4325f1e1291ec9e1c8b3c8b66c6f8deac45084eba4d2b8a4b9d1e22e4365da68963e489cf66a6fc9a8c8858b2eb09ef0ab8c18bd9ccd5d507dbd10396" },
    @{ Url = "https://cdn.modrinth.com/data/ccKDOlHs/versions/wbdHEItB/owo-lib-neoforge-0.12.15.6-beta.1%2B1.21.jar"; File = "owo-lib-neoforge-0.12.15.6-beta.1+1.21.jar"; Sha512 = "fc843ef350c4af6748d9fd6ecd3c28f96262cf46d46a8329029f49ea4f9eb87238113a8a415e8bba2c4f346c718bf450194f6f5823dfbf1ae7312529a81c3e5c" },
    @{ Url = "https://cdn.modrinth.com/data/gedNE4y2/versions/HJZB6bmA/player-animation-lib-forge-2.0.4%2B1.21.1.jar"; File = "player-animation-lib-forge-2.0.4+1.21.1.jar"; Sha512 = "fc00450fb6c95ec1779021bdc726122dacb5915c6baddaacc981cd221b01b8db35f2a0dfde5d6fa6766d877266dc82f58854f571ea53cc5c4d468b80e1548a5f" },
    @{ Url = "https://cdn.modrinth.com/data/QAGBst4M/versions/kmN5PWk9/puzzleslib-v21.1.66-mc1.21.1%2Bneoforge.jar"; File = "puzzleslib-v21.1.66-mc1.21.1+neoforge.jar"; Sha512 = "d265016586d39d7e0ac63b064fcad6fd64df79ce885ae81aa1d7a51ba32b4c6849c4b3021b563667eb392599512fe193adfa52b40d99a101ab411dd0b5c5d484" },
    @{ Url = "https://cdn.modrinth.com/data/G1hIVOrD/versions/x99nCLTm/resourcefullib-neoforge-1.21-3.0.12.jar"; File = "resourcefullib-neoforge-1.21-3.0.12.jar"; Sha512 = "a9d20e345faa9bcb297bd95ac9524205834804d1bb13518397dd4f7f62b352b08c3339ee7f7870d3669078ceeb33d5c31ea527aecce4b31d62ec1ff7d8b562c8" },
    @{ Url = "https://cdn.modrinth.com/data/6avVoBVB/versions/Zb6dytvm/SimplyTooltips-neoforge-0.1.5.jar"; File = "SimplyTooltips-neoforge-0.1.5.jar"; Sha512 = "7be6beb5f72c03b7c9f44568c11577f2ba50aec8d16af34d860294718cd2ab550691a8e82756d96c6f0bdd1111e2de8aa68db970c5762be659ad4aec69940ebd" },
    @{ Url = "https://cdn.modrinth.com/data/nmoqTijg/versions/K13jerwk/sophisticatedcore-1.21.1-1.5.56.2579.jar"; File = "sophisticatedcore-1.21.1-1.5.56.2579.jar"; Sha512 = "2ee5efa4415ca5bdb489a7bc818b8a8339ec7fe8ff3512aabe621cff46f03c58a7b846bdec5fa14d21918055bb41a3ffa364c4fbfc59ffc99d6bc64014116aeb" },
    @{ Url = "https://cdn.modrinth.com/data/Ua7DFN59/versions/2prKITKh/YungsApi-1.21.1-NeoForge-5.1.9.jar"; File = "YungsApi-1.21.1-NeoForge-5.1.9.jar"; Sha512 = "7e3cf0b429e8a1c51dca094c2d8eabf12245bb42cbcd8b6e3e54959f931bef93201b81a08d200b417059aaa438e8eb445c3978a09568597bfb588199b7775967" }
)

Write-Host ">>> 下載與校驗 $($Mods.Count) 個伺服端模組..."
foreach ($m in $Mods) {
    $dest = Join-Path "mods" $m.File
    if (Test-Path $dest) {
        $curHash = (Get-FileHash -Path $dest -Algorithm SHA512).Hash.ToLower()
        if ($curHash -eq $m.Sha512) {
            Write-Host "  [OK] $($m.File)"
            continue
        }
    }
    Write-Host "  [DL] $($m.File)"
    Invoke-WebRequest -Uri $m.Url -OutFile $dest -UserAgent "Antigravity-ModpackBuilder/1.0"
    $gotHash = (Get-FileHash -Path $dest -Algorithm SHA512).Hash.ToLower()
    if ($gotHash -ne $m.Sha512) {
        Remove-Item $dest -Force
        throw "SHA-512 校驗失敗：$($m.File)"
    }
}

if (-not (Test-Path "user_jvm_args.txt")) {
    @"
-Xms4G
-Xmx8G
-XX:+UseG1GC
-XX:+ParallelRefProcEnabled
-XX:MaxGCPauseMillis=200
-XX:+UnlockExperimentalVMOptions
-XX:+DisableExplicitGC
-XX:+AlwaysPreTouch
-XX:G1NewSizePercent=30
-XX:G1MaxNewSizePercent=40
-XX:G1HeapRegionSize=8M
-XX:G1ReservePercent=20
-XX:G1HeapWastePercent=5
-XX:G1MixedGCCountTarget=4
-XX:InitiatingHeapOccupancyPercent=15
-XX:G1MixedGCLiveThresholdPercent=90
-XX:G1RSetUpdatingPauseTimePercent=5
-XX:SurvivorRatio=32
-XX:+PerfDisableSharedMem
-XX:MaxTenuringThreshold=1
"@ | Set-Content -Path "user_jvm_args.txt" -Encoding UTF8
}

@"
@echo off
if not exist eula.txt (
  echo eula=false> eula.txt
  echo 請將 eula.txt 中的 eula=false 改為 eula=true，再重新執行 start_server.bat
  pause
  exit /b 0
)
call run.bat nogui
"@ | Set-Content -Path "start_server.bat" -Encoding UTF8

Write-Host ">>> 全部完成！請同意 eula.txt 後執行 start_server.bat"
