from aws_cdk import (
    # Duration,
    Stack,
    RemovalPolicy,
    Duration,
    aws_s3 as s3,
    aws_sns as sns,
    aws_sqs as sqs,
    aws_sns_subscriptions as sns_subs,
    aws_lambda as _lambda,
    aws_lambda_event_sources as lambda_event_sources,
    aws_s3_notifications as s3n,
)
from constructs import Construct

class ThumbnailFanoutCdkStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        base_name = "jay-thumbnail"

        input_bucket_name = f"{base_name}-input"
        output_bucket_name = f"{input_bucket_name}-resized"

        input_bucket = s3.Bucket(
            self,
            "InputBucket",
            bucket_name=input_bucket_name,
            auto_delete_objects=True,
            removal_policy=RemovalPolicy.DESTROY,
        )

        output_bucket = s3.Bucket(
            self,
            "OutputBucket",
            bucket_name=output_bucket_name,
            auto_delete_objects=True,
            removal_policy=RemovalPolicy.DESTROY,
        )

        topic = sns.Topic(self, "S3EventsTopic")
        queue = sqs.Queue(self, "ThumbnailQueue")

        topic.add_subscription(sns_subs.SqsSubscription(queue))

        input_bucket.add_event_notification(
            s3.EventType.OBJECT_CREATED,
            s3n.SnsDestination(topic),
        )

        function = _lambda.Function(
            self,
            "ThumbnailFunction",
            runtime=_lambda.Runtime.PYTHON_3_9,
            handler="lambda_function.lambda_handler",
            code=_lambda.Code.from_asset("lambda_src"),
            timeout=Duration.seconds(30),
            memory_size=1024,
        )

        function.add_event_source(
            lambda_event_sources.SqsEventSource(queue, batch_size=1)
        )

        input_bucket.grant_read(function)
        output_bucket.grant_read_write(function)