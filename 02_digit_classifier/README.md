# Project 2: Digit Classifier with Neural Network

Reads handwritten digits with a NumPy network written from scratch and with
TensorFlow/Keras models, from the command line or a web page with a drawing pad.

📘 **[Read the project book (PDF, 38 pages)](AI_Sunday_Project02_Digit_Classifier.pdf)**

<img src="docs/app_draw.png" alt="Web app reading a hand-drawn 3" width="600">

## Deploy on AWS Lambda

📗 **[AWS Lambda AI Deployment Simplified (PDF)](https://github.com/srinipusuluri/ai_books/blob/main/AWS_Lambda_AI_Deployment_Simplified_Pusuluri.pdf)**: Docker or zip, public
link, API Gateway, CloudFormation, websites, apps and Salesforce.
Code and AWS configuration are in [aws_lambda/](aws_lambda/).

Live demo: <https://zoww65r6otnyt3sppuqs7beqda0hqjnn.lambda-url.us-east-2.on.aws/>
(may be switched off later).

## Setup

    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt

Trained models are included in `models/`, so you can run the app straight away.
To train them again (about 30 minutes on an Apple M4 CPU):

    python train_all.py

## Run

    streamlit run app.py                     # draw or upload a digit
    python -m examples.make_samples
    python predict.py samples/digit_0.png
    python -m unittest -v
    python robustness.py
    python experiments.py                    # also slow
    python -m examples.ch04_data             # chapter examples

## Results on the 10,000 test digits

| Model | Weights | Accuracy | Mistakes |
|-------|---:|---:|---:|
| Linear | 7,850 | 92.58% | 742 |
| NumPy network | 101,770 | 97.36% | 264 |
| MLP | 101,770 | 97.78% | 222 |
| CNN | 121,930 | 99.18% | 82 |
| CNN with augmentation | 121,930 | 99.20% | 80 |

With digits shifted by 3 pixels: MLP 20.0%, CNN 49.5%, augmented CNN 97.2%.

These are single training runs; results can differ slightly between computers.

<img src="docs/robust.png" alt="Accuracy on shifted and rotated digits" width="650">

## Data

MNIST, downloaded on first use by `keras.datasets.mnist`. Keras documents the
copyright as Yann LeCun and Corinna Cortes, under CC BY-SA 3.0.
