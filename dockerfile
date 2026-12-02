FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir streamlit mysql-connector-python

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app_streamlit.py", "--server.address=0.0.0.0", "--server.port=8501"]