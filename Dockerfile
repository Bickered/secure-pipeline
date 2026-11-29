FROM python:3.12-alpine

WORKDIR /app

# Update packages to reduce vulnerabilities
RUN apk update && apk upgrade --no-cache

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]