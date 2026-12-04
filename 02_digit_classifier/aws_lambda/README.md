# AWS Lambda AI Deployment Simplified

Deploy the handwritten Digit Classifier (AI Sunday, Project 2) to AWS Lambda,
validate it from the outside and use it from websites, apps and Salesforce.

Book: [AWS Lambda AI Deployment Simplified (PDF)](https://github.com/srinipusuluri/ai_books/blob/main/AWS_Lambda_AI_Deployment_Simplified_Pusuluri.pdf)

![AWS architecture](figures/architecture.png)

## Quick start

    python3 -m venv .venv && source .venv/bin/activate
    pip install -r app/requirements.txt
    python deploy/export_weights.py && python deploy/make_samples.py
    python -m unittest -v tests.test_handler
    python deploy/serve.py                      # http://localhost:8000

    aws login --profile digitbook --region us-east-2
    export AWS_PROFILE=digitbook AWS_REGION=us-east-2
    ./deploy/deploy_zip.sh                      # no Docker
    ./deploy/deploy_container.sh                # Docker + TensorFlow
    ./deploy/validate.sh https://YOUR-ADDRESS/
    ./deploy/cleanup.sh                         # remove everything

Plain AWS commands without helper functions (new names each time):

    APP=my-app ./deploy/commands_zip.sh         # or commands_container.sh
    APP=my-app ./deploy/commands_delete.sh

Public Function URLs can be called by anyone and are billed to your account.

## Folders

| Folder | Contents |
|---|---|
| `app/` | Lambda handler, model, web page, Dockerfile |
| `deploy/` | deploy, test, validate and clean-up scripts, CloudFormation template |
| `integrations/` | iframe, fetch widget, Python, Streamlit, Salesforce components |
| `tests/` | handler tests, NumPy versus Keras check |

The Salesforce components passed a check-only deployment (3/3 Apex tests) and
were not installed in an org. Run all commands from this folder.

Data: MNIST via Keras (Yann LeCun and Corinna Cortes, CC BY-SA 3.0).
