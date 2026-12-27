FROM python:3.13-slim-bookworm@sha256:a1165e272e578941b84abc79e4ab38a0305cd12803a5c4247979ac7655f4d641
RUN apt-get update && apt-get install -y --no-install-recommends bash curl ca-certificates tmux asciinema util-linux procps && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /opt/requirements.txt
RUN pip install --no-cache-dir --only-binary=:all: --require-hashes -r /opt/requirements.txt
ENV OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
COPY . /tests/
RUN mkdir -p /app && mkdir -p /opt/force && cp -r /tests/lib /tests/input.json /tests/apply_model.py /opt/force/ && chmod -R a+rX /opt/force && chmod 700 /tests && chmod +x /tests/author_grader.sh
