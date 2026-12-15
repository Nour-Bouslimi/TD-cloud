terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "8.12.0"
    }
  }
}

provider "aws" {
  region = "eu-west-3"

  access_key                  = "test"
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_requesting_account_id  = true
  skip_metadata_api_check     = true
}
resource "aws_vpc" "vpc" {
  cidr_block = "10.0.0.0/16"
}