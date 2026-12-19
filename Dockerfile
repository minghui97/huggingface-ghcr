FROM python:3.8

COPY ./requirements.txt /webapp/requirements.txt

WORKDIR /webapp

RUN pip install -r requirements.txt

COPY webapp/ /webapp/
COPY LICENSE GPT2-LICENSE /licenses/
ENV TRANSFORMERS_OFFLINE=1 TF_CPP_MIN_LOG_LEVEL=2 OMP_NUM_THREADS=1 TF_NUM_INTRAOP_THREADS=2 TF_NUM_INTEROP_THREADS=1 HOME=/tmp
USER 65534
EXPOSE 8000
ENTRYPOINT ["uvicorn"]
CMD ["--host","0.0.0.0","--port","8000","main:app"]
