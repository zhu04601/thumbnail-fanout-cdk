import aws_cdk as core
import aws_cdk.assertions as assertions

from thumbnail_fanout_cdk.thumbnail_fanout_cdk_stack import ThumbnailFanoutCdkStack

# example tests. To run these tests, uncomment this file along with the example
# resource in thumbnail_fanout_cdk/thumbnail_fanout_cdk_stack.py
def test_sqs_queue_created():
    app = core.App()
    stack = ThumbnailFanoutCdkStack(app, "thumbnail-fanout-cdk")
    template = assertions.Template.from_stack(stack)

#     template.has_resource_properties("AWS::SQS::Queue", {
#         "VisibilityTimeout": 300
#     })
