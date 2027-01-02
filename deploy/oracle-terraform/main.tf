locals {
  compartment_id = var.compartment_ocid == null ? var.tenancy_ocid : (trimspace(var.compartment_ocid) != "" ? trimspace(var.compartment_ocid) : var.tenancy_ocid)

  resolved_ssh_public_key = trimspace(var.ssh_public_key) != "" ? trimspace(var.ssh_public_key) : (
    trimspace(var.ssh_public_key_path) != "" ? trimspace(file(pathexpand(var.ssh_public_key_path))) : ""
  )

  resolved_motd = trimspace(var.motd) != "" ? trimspace(var.motd) : "Aetherial Realms v${var.pack_version} | MC 1.21.1 NeoForge"

  ad_count    = length(data.oci_identity_availability_domains.ads.availability_domains)
  selected_ad = data.oci_identity_availability_domains.ads.availability_domains[var.availability_domain_index % local.ad_count].name
}

data "oci_identity_availability_domains" "ads" {
  compartment_id = var.tenancy_ocid
}

data "oci_core_images" "ubuntu" {
  compartment_id           = local.compartment_id
  operating_system         = "Canonical Ubuntu"
  operating_system_version = "24.04"
  shape                    = var.shape
  state                    = "AVAILABLE"
  sort_by                  = "TIMECREATED"
  sort_order               = "DESC"

  filter {
    name   = "display_name"
    values = ["^Canonical-Ubuntu-24\\.04-(aarch64-)?[0-9]{4}\\.[0-9]{2}\\.[0-9]{2}-.*"]
    regex  = true
  }
}

resource "oci_core_vcn" "mc_vcn" {
  compartment_id = local.compartment_id
  display_name   = "${var.instance_display_name}-vcn"
  cidr_blocks    = [var.vcn_cidr]
  dns_label      = "aetherialvcn"
}

resource "oci_core_internet_gateway" "mc_igw" {
  compartment_id = local.compartment_id
  vcn_id         = oci_core_vcn.mc_vcn.id
  display_name   = "${var.instance_display_name}-igw"
  enabled        = true
}

resource "oci_core_route_table" "mc_rt" {
  compartment_id = local.compartment_id
  vcn_id         = oci_core_vcn.mc_vcn.id
  display_name   = "${var.instance_display_name}-rt"

  route_rules {
    description       = "對外網際網路預設路由"
    destination       = "0.0.0.0/0"
    destination_type  = "CIDR_BLOCK"
    network_entity_id = oci_core_internet_gateway.mc_igw.id
  }
}

resource "oci_core_security_list" "mc_seclist" {
  compartment_id = local.compartment_id
  vcn_id         = oci_core_vcn.mc_vcn.id
  display_name   = "${var.instance_display_name}-seclist"

  egress_security_rules {
    description = "允許所有對外連線"
    destination = "0.0.0.0/0"
    protocol    = "all"
    stateless   = false
  }

  ingress_security_rules {
    description = "SSH 管理連線 (TCP 22)"
    protocol    = "6"
    source      = var.ssh_allowed_cidr
    stateless   = false

    tcp_options {
      min = 22
      max = 22
    }
  }

  ingress_security_rules {
    description = "Minecraft Java 伺服端主埠 (TCP)"
    protocol    = "6"
    source      = "0.0.0.0/0"
    stateless   = false

    tcp_options {
      min = var.minecraft_port
      max = var.minecraft_port
    }
  }

  ingress_security_rules {
    description = "Simple Voice Chat 距離語音 (UDP)"
    protocol    = "17"
    source      = "0.0.0.0/0"
    stateless   = false

    udp_options {
      min = var.voicechat_port
      max = var.voicechat_port
    }
  }

  ingress_security_rules {
    description = "ICMP Path MTU Discovery (Type 3 Code 4)"
    protocol    = "1"
    source      = "0.0.0.0/0"
    stateless   = false

    icmp_options {
      type = 3
      code = 4
    }
  }
}

resource "oci_core_subnet" "mc_public_subnet" {
  compartment_id             = local.compartment_id
  vcn_id                     = oci_core_vcn.mc_vcn.id
  display_name               = "${var.instance_display_name}-public-subnet"
  cidr_block                 = var.subnet_cidr
  dns_label                  = "mcpublic"
  prohibit_public_ip_on_vnic = false
  route_table_id             = oci_core_route_table.mc_rt.id
  security_list_ids          = [oci_core_security_list.mc_seclist.id]
}

resource "oci_core_instance" "mc_server" {
  availability_domain = local.selected_ad
  compartment_id      = local.compartment_id
  display_name        = var.instance_display_name
  shape               = var.shape

  shape_config {
    ocpus         = var.ocpus
    memory_in_gbs = var.memory_in_gbs
  }

  source_details {
    source_type             = "image"
    source_id               = data.oci_core_images.ubuntu.images[0].id
    boot_volume_size_in_gbs = var.boot_volume_size_in_gbs
  }

  create_vnic_details {
    subnet_id        = oci_core_subnet.mc_public_subnet.id
    assign_public_ip = true
    display_name     = "${var.instance_display_name}-vnic"
    hostname_label   = "aetherialmc"
  }

  metadata = {
    ssh_authorized_keys = local.resolved_ssh_public_key
    user_data = base64encode(templatefile("${path.module}/cloud-init.yaml.tftpl", {
      pack_version                = var.pack_version
      online_mode                 = tostring(var.online_mode)
      max_players                 = var.max_players
      view_distance               = var.view_distance
      simulation_distance         = var.simulation_distance
      motd                        = local.resolved_motd
      install_script_url          = var.install_script_url
      players_sleeping_percentage = var.players_sleeping_percentage
      swthb_teleport_delay        = var.swthb_teleport_delay
      discord_webhook_url         = var.discord_webhook_url
      minecraft_port              = var.minecraft_port
      voicechat_port              = var.voicechat_port
    }))
  }

  preserve_boot_volume = false

  lifecycle {
    ignore_changes = [
      source_details[0].source_id,
      metadata["user_data"],
    ]

    precondition {
      condition     = !var.enforce_always_free_limits || var.shape == "VM.Standard.A1.Flex"
      error_message = "Always Free 防呆攔截：目前僅 VM.Standard.A1.Flex 適合免費執行整合包伺服端。若確定要開付費規格，請將 enforce_always_free_limits 設為 false。"
    }

    precondition {
      condition     = !var.enforce_always_free_limits || var.ocpus <= 2
      error_message = "Always Free 防呆攔截：自 2026/06 起 Always Free Ampere A1 配額上限為 2 OCPU（你填了 ${var.ocpus}）。若確定升級付費，請將 enforce_always_free_limits 設為 false。"
    }

    precondition {
      condition     = !var.enforce_always_free_limits || var.memory_in_gbs <= 12
      error_message = "Always Free 防呆攔截：自 2026/06 起 Always Free Ampere A1 記憶體上限為 12 GB（你填了 ${var.memory_in_gbs}）。若確定升級付費，請將 enforce_always_free_limits 設為 false。"
    }

    precondition {
      condition     = !var.enforce_always_free_limits || var.boot_volume_size_in_gbs <= 200
      error_message = "Always Free 防呆攔截：Always Free 區塊儲存（含開機碟）總上限為 200 GB（你填了 ${var.boot_volume_size_in_gbs}）。"
    }

    precondition {
      condition     = local.resolved_ssh_public_key != ""
      error_message = "必須提供 ssh_public_key 或 ssh_public_key_path，否則建立後將無法透過 SSH 登入管理伺服器。"
    }

    precondition {
      condition     = length(data.oci_core_images.ubuntu.images) > 0
      error_message = "在區域 ${var.region} 找不到符合 ${var.shape} 的 Canonical Ubuntu 24.04 映像，請確認 region 與 shape 是否正確。"
    }
  }
}
