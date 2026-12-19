# AWS Serverless Order Processing Architecture

## 1. Project Overview

A serverless order processing application built using AWS services.

The application receives customer orders through API Gateway,
validates them using AWS Lambda, and stores valid orders
in Amazon DynamoDB.

## 2. AWS Services

- Amazon API Gateway
- AWS Lambda
- AWS IAM
- Amazon DynamoDB
- Amazon CloudWatch

## 3. Architecture

Customer
   |
   v
API Gateway
   |
   v
AWS Lambda
   |
   v
Order Validation
   |
   v
DynamoDB
   |
   v
Order Successfully Stored

CloudWatch captures Lambda execution logs.

## 4. Lambda Configuration

Function Name: order-validator-lambda

Runtime: Python 3.15

Handler: lambda_function.lambda_handler

## 5. IAM Configuration

Execution Role:
Lambda-OrderProcessing-ExecutionRole

Attached Permissions:

- AWSLambdaBasicExecutionRole
- Lambda-OrderProcessing-DynamoDBAccess

Security:
- Least privilege access
- Temporary IAM credentials
- No hardcoded AWS access keys

## 6. DynamoDB Configuration

Table Name: orders

Partition Key: order_id

Key Type: String

Stored Attributes:
- order_id
- customer_name
- product
- amount

## 7. Application Features

- JSON request parsing
- Base64 request decoding
- Input validation
- Order amount validation
- DynamoDB integration using Boto3
- Duplicate order ID protection
- Exception handling
- CloudWatch logging

## 8. Testing

Successfully tested Lambda execution.

Verified HTTP 201 response and DynamoDB order persistence.
