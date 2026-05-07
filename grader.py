import boto3
import requests
from botocore.exceptions import ClientError

REGION = "us-east-2"
TAG_VALUE = "module-12"
AMI_TEMPLATE_TAG = "module-11-template"
DYNAMODB_TABLE_NAME = "module-12-entries"
RESULT_FILE = "module-12-results.txt"

session = boto3.Session(region_name=REGION)

ec2 = session.client("ec2")
dynamodb = session.client("dynamodb")
elbv2 = session.client("elbv2")
asg = session.client("autoscaling")
rds = session.client("rds")

grandTotal = 0
lines = []


def write(line=""):
    print(line)
    lines.append(line)


def pass_fail(test_name, required, actual, hint=""):
    global grandTotal

    if required == actual:
        grandTotal += 1
        write(f"PASS: {test_name} | required={required}, actual={actual}")
    else:
        write(f"FAIL: {test_name} | required={required}, actual={actual}")
        if hint:
            write(f"Hint: {hint}")
    write()


def get_name_tag(tags):
    for tag in tags or []:
        if tag.get("Key") == "Name":
            return tag.get("Value")
    return None


def count_amis():
    response = ec2.describe_images(
        Owners=["self"],
        Filters=[
            {
                "Name": "tag:Name",
                "Values": [AMI_TEMPLATE_TAG]
            }
        ]
    )
    return len(response.get("Images", []))


def count_dynamodb_tables():
    count = 0

    paginator = dynamodb.get_paginator("list_tables")

    for page in paginator.paginate():
        for table_name in page.get("TableNames", []):
            try:
                table = dynamodb.describe_table(TableName=table_name)["Table"]
                arn = table["TableArn"]

                tags = dynamodb.list_tags_of_resource(
                    ResourceArn=arn
                ).get("Tags", [])

                if get_name_tag(tags) == TAG_VALUE:
                    count += 1

            except ClientError:
                pass

    if count >= 1:
        return 1

    return 0

def count_dynamodb_items():
    try:
        response = dynamodb.scan(
            TableName=DYNAMODB_TABLE_NAME,
            Select="COUNT"
        )

        count = response.get("Count", 0)

        if count >= 1:
            return 1

        return 0

    except ClientError:
        return 0

def count_rds_snapshots():
    count = 0

    try:
        paginator = rds.get_paginator("describe_db_snapshots")

        for page in paginator.paginate(SnapshotType="manual"):
            count += len(page.get("DBSnapshots", []))

    except ClientError:
        return 0

    return count


def count_rds_subnet_groups():
    count = 0

    try:
        paginator = rds.get_paginator("describe_db_subnet_groups")

        for page in paginator.paginate():
            count += len(page.get("DBSubnetGroups", []))

    except ClientError:
        return 0

    return count


def count_security_groups():
    response = ec2.describe_security_groups(
        Filters=[
            {
                "Name": "tag:Name",
                "Values": [TAG_VALUE]
            }
        ]
    )
    return len(response.get("SecurityGroups", []))


def http_200_check():
    try:
        lbs = elbv2.describe_load_balancers()["LoadBalancers"]

        for lb in lbs:
            arn = lb["LoadBalancerArn"]

            tag_response = elbv2.describe_tags(ResourceArns=[arn])
            tags = tag_response["TagDescriptions"][0].get("Tags", [])

            if get_name_tag(tags) == TAG_VALUE:
                url = "http://" + lb["DNSName"]

                try:
                    response = requests.get(url, timeout=15)

                    if response.status_code == 200:
                        return 1

                except requests.RequestException:
                    return 0

        return 0

    except ClientError:
        return 0


def count_ec2_instances():
    response = ec2.describe_instances(
        Filters=[
            {
                "Name": "tag:Name",
                "Values": [TAG_VALUE]
            },
            {
                "Name": "instance-state-name",
                "Values": ["pending", "running"]
            }
        ]
    )

    count = 0

    for reservation in response.get("Reservations", []):
        count += len(reservation.get("Instances", []))

    return count


def count_subnets():
    response = ec2.describe_subnets(
        Filters=[
            {
                "Name": "tag:Name",
                "Values": [TAG_VALUE]
            }
        ]
    )
    return len(response.get("Subnets", []))


def count_asgs():
    count = 0

    paginator = asg.get_paginator("describe_auto_scaling_groups")

    for page in paginator.paginate():
        for group in page.get("AutoScalingGroups", []):
            if get_name_tag(group.get("Tags", [])) == TAG_VALUE:
                count += 1

    return count


write("Final Project")
write("Khushi Prajapati")
write("A20550037")
write("=================================")
write(f"Region: {REGION}")
write(f"Tag checked: {TAG_VALUE}")
write()

pass_fail(
    "1 AMI tagged module-11-template",
    1,
    count_amis(),
    "Make sure your Module 11 AMI exists in the same region and has tag Name=module-11-template."
)

pass_fail(
    "1 DynamoDB Table tagged module-12",
    1,
    count_dynamodb_tables(),
    "Check aws_dynamodb_table.entries and tag Name=module-12."
)

pass_fail(
    "1 item present in DynamoDB table",
    1,
    count_dynamodb_items(),
    "Run the aws dynamodb put-item command after terraform apply."
)

pass_fail(
    "0 RDS Snapshots",
    0,
    count_rds_snapshots(),
    "Delete old manual RDS snapshots in us-east-2 if they still exist."
)

pass_fail(
    "0 RDS subnet groups",
    0,
    count_rds_subnet_groups(),
    "Delete old RDS subnet groups in us-east-2 if they still exist."
)

pass_fail(
    "1 Security Groups tagged module-12",
    1,
    count_security_groups(),
    "Check that exactly two security groups have tag Name=module-12."
)

pass_fail(
    "HTTP check returns HTTP 200",
    1,
    http_200_check(),
    "Wait a few minutes for the load balancer and instances, then run grader again."
)

pass_fail(
    "3 EC2 instances tagged module-12",
    3,
    count_ec2_instances(),
    "Check Auto Scaling Group desired/min/max capacity is 3."
)

pass_fail(
    "3 subnets tagged module-12",
    3,
    count_subnets(),
    "Check the three aws_subnet resources."
)

pass_fail(
    "1 Auto Scaling Group tagged module-12",
    1,
    count_asgs(),
    "Check aws_autoscaling_group.app and tag Name=module-12."
)

write(f"grandTotal={grandTotal}/10")

with open(RESULT_FILE, "w") as f:
    f.write("\n".join(lines))
