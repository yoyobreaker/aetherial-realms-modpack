provider "oci" {
  auth                = var.auth != null && var.auth != "" ? var.auth : null
  config_file_profile = var.config_file_profile != null && var.config_file_profile != "" ? var.config_file_profile : null
  tenancy_ocid        = var.user_ocid != null && var.user_ocid != "" ? var.tenancy_ocid : null
  user_ocid           = var.user_ocid != null && var.user_ocid != "" ? var.user_ocid : null
  fingerprint         = var.fingerprint != null && var.fingerprint != "" ? var.fingerprint : null
  private_key_path    = var.private_key_path != null && var.private_key_path != "" ? pathexpand(var.private_key_path) : null
  region              = var.region
}
