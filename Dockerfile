FROM python:3.10

RUN pip install flask selenium redis

WORKDIR /app
COPY app.py /app/app.py

CMD ["python3", "app.py"]
