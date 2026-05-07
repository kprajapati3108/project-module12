variable "aws_region" {
  type        = string
  description = "AWS region"
  default     = "us-east-2"
}

variable "instance_type" {
  type        = string
  description = "EC2 instance type"
  default     = "t3.micro"
}

variable "item_tag" {
  type        = string
  description = "Tag value for Module 12 resources"
  default     = "module-12"
}

variable "item_tag_template" {
  type        = string
  description = "Existing AMI tag from Module 11 template"
  default     = "module-11-template"
}

variable "dynamodb_table_name" {
  type        = string
  description = "DynamoDB table name"
  default     = "module-12-entries"
}
