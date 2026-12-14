#!/usr/bin/env bash
# Provisions an AWS VPC with 1 Public Subnet (EC2/Nginx) and 2 Private Subnets (RDS MySQL)
set -euo pipefail

AWS_REGION="${AWS_REGION:-ap-south-1}"
VPC_CIDR="10.0.0.0/16"

VPC_ID=$(aws ec2 create-vpc --cidr-block "$VPC_CIDR" --region "$AWS_REGION" \
  --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=infrapulse-vpc}]' \
  --query 'Vpc.VpcId' --output text)

aws ec2 modify-vpc-attribute --vpc-id "$VPC_ID" --enable-dns-support --region "$AWS_REGION"
aws ec2 modify-vpc-attribute --vpc-id "$VPC_ID" --enable-dns-hostnames --region "$AWS_REGION"

IGW_ID=$(aws ec2 create-internet-gateway --region "$AWS_REGION" \
  --tag-specifications 'ResourceType=internet-gateway,Tags=[{Key=Name,Value=infrapulse-igw}]' \
  --query 'InternetGateway.InternetGatewayId' --output text)
aws ec2 attach-internet-gateway --vpc-id "$VPC_ID" --internet-gateway-id "$IGW_ID" --region "$AWS_REGION"

PUB_SUBNET=$(aws ec2 create-subnet --vpc-id "$VPC_ID" --cidr-block "10.0.1.0/24" \
  --availability-zone "${AWS_REGION}a" --region "$AWS_REGION" \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=infrapulse-public-1a}]' \
  --query 'Subnet.SubnetId' --output text)
aws ec2 modify-subnet-attribute --subnet-id "$PUB_SUBNET" --map-public-ip-on-launch --region "$AWS_REGION"

PRIV_SUBNET_A=$(aws ec2 create-subnet --vpc-id "$VPC_ID" --cidr-block "10.0.10.0/24" \
  --availability-zone "${AWS_REGION}a" --region "$AWS_REGION" \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=infrapulse-private-1a}]' \
  --query 'Subnet.SubnetId' --output text)

PRIV_SUBNET_B=$(aws ec2 create-subnet --vpc-id "$VPC_ID" --cidr-block "10.0.20.0/24" \
  --availability-zone "${AWS_REGION}b" --region "$AWS_REGION" \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=infrapulse-private-1b}]' \
  --query 'Subnet.SubnetId' --output text)

PUB_RT=$(aws ec2 create-route-table --vpc-id "$VPC_ID" --region "$AWS_REGION" \
  --tag-specifications 'ResourceType=route-table,Tags=[{Key=Name,Value=infrapulse-public-rt}]' \
  --query 'RouteTable.RouteTableId' --output text)
aws ec2 create-route --route-table-id "$PUB_RT" --destination-cidr-block "0.0.0.0/0" --gateway-id "$IGW_ID" --region "$AWS_REGION"
aws ec2 associate-route-table --subnet-id "$PUB_SUBNET" --route-table-id "$PUB_RT" --region "$AWS_REGION"

echo "VPC: $VPC_ID | Public: $PUB_SUBNET | Private A: $PRIV_SUBNET_A | Private B: $PRIV_SUBNET_B"
