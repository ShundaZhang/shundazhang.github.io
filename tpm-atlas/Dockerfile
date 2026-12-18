FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    swtpm libtss2-tcti-swtpm0 tpm2-tools openssl python3 \
    && rm -rf /var/lib/apt/lists/*
USER 65534:65534
WORKDIR /tmp
ENTRYPOINT ["/bin/bash","-s"]
