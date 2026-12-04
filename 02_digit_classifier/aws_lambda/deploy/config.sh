# Settings shared by all deploy scripts. Change them here.
export AWS_REGION=${AWS_REGION:-us-east-2}
export AWS_DEFAULT_REGION=$AWS_REGION
export AWS_PAGER=""
export FUNCTION=digit-classifier          # container image version
export ZIP_FUNCTION=digit-classifier-zip  # small zip version
export REPOSITORY=digit-classifier        # ECR repository
export ROLE=digit-classifier-lambda-role
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
export ROOT
