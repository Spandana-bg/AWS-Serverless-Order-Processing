import json
import logging
import base64
import boto3
import os

from decimal import Decimal
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Connect to DynamoDB
dynamodb = boto3.resource("dynamodb")

# Get DynamoDB table name from environment variable
table_name = os.environ.get("ORDERS_TABLE", "orders")
table = dynamodb.Table(table_name)


def create_response(status_code, message, data=None):

    response_body = {
        "message": message
    }

    if data is not None:
        response_body["data"] = data

    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps(response_body)
    }


def lambda_handler(event, context):

    logger.info("Order Validator Lambda started")

    try:

        # Extract request body
        body = event.get("body")

        if body is None:
            body = event

        # Decode Base64 if required
        if event.get("isBase64Encoded", False):
            body = base64.b64decode(body).decode("utf-8")

        # Convert JSON string into Python dictionary
        if isinstance(body, str):
            order = json.loads(body)
        elif isinstance(body, dict):
            order = body
        else:
            return create_response(400, "Invalid request body")

        # Extract order details
        order_id = order.get("order_id")
        customer_name = order.get("customer_name")
        product = order.get("product")
        amount = order.get("amount")

        # Validate mandatory fields
        if (
            order_id is None or
            customer_name is None or
            product is None or
            amount is None
        ):
            return create_response(
                400,
                "Missing mandatory order details"
            )

        # Validate amount
        if (
            isinstance(amount, bool) or
            not isinstance(amount, (int, float)) or
            amount <= 0
        ):
            return create_response(
                400,
                "Order amount must be a positive number"
            )

        # Validate text fields
        if not all(
            isinstance(value, str) and value.strip()
            for value in [order_id, customer_name, product]
        ):
            return create_response(
                400,
                "Order details must contain valid text"
            )

        logger.info("Order validation successful: %s", order_id)

        # Prepare DynamoDB item
        item = {
            "order_id": order_id,
            "customer_name": customer_name,
            "product": product,
            "amount": Decimal(str(amount))
        }

        # Insert order into DynamoDB
        try:
            table.put_item(
                Item=item,
                ConditionExpression="attribute_not_exists(order_id)"
            )

        except ClientError as error:

            error_code = error.response["Error"]["Code"]

            if error_code == "ConditionalCheckFailedException":
                logger.warning("Duplicate order: %s", order_id)

                return create_response(
                    409,
                    "Order already exists"
                )

            raise

        logger.info("Order successfully saved: %s", order_id)

        return create_response(
            201,
            "Order validated and saved successfully",
            {
                "order_id": order_id,
                "customer_name": customer_name,
                "product": product,
                "amount": amount
            }
        )

    except json.JSONDecodeError:

        logger.warning("Invalid JSON received")

        return create_response(
            400,
            "Request body contains invalid JSON"
        )

    except Exception:

        logger.exception("Unexpected error during order processing")

        return create_response(
            500,
            "Internal server error"
        )

