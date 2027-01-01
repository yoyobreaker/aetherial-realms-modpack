# 多架構支援：同時相容一般 x86_64 PC 與 Oracle Cloud Ampere ARM64 免費主機
FROM eclipse-temurin:21-jre

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl unzip bash ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

WORKDIR /data
EXPOSE 25565/tcp 24454/udp

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
