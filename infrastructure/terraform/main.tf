# Minimal Terraform stub for Databricks workspace resources.
# Extend with provider blocks and module calls for production deployments.

terraform {
  required_version = ">= 1.5.0"
  required_providers {
    databricks = {
      source  = "databricks/databricks"
      version = "~> 1.38"
    }
  }
}

variable "catalog_name" {
  description = "Unity Catalog name for medallion schemas"
  type        = string
  default     = "dsap_catalog"
}

# Example: bronze/silver/gold schemas (pseudo-resource comments for portfolio)
# resource "databricks_schema" "bronze" { catalog_name = var.catalog_name name = "bronze" }
# resource "databricks_schema" "silver" { catalog_name = var.catalog_name name = "silver" }
# resource "databricks_schema" "gold"   { catalog_name = var.catalog_name name = "gold" }

output "catalog_name" {
  description = "Target Unity Catalog"
  value       = var.catalog_name
}
