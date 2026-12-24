FROM python:3.12-slim@sha256:5e2bdb1b0d542d5039cffb8181c65930093949194a65c365dfb1b0fe13a4fa5b AS build
WORKDIR /src
COPY . .
ARG REVISION
RUN python3 scripts/build_cloudflare_pages.py \
    && python3 scripts/build_nginx_config.py dist nginx.conf "$REVISION"

FROM nginx:1.30.4@sha256:d5792f71a9496b833bc08ea834a758c46e2b6a6306c10f4be926f38a656cdc1c
ARG REVISION
LABEL org.opencontainers.image.title="site-lf-solucoes" \
      org.opencontainers.image.revision="$REVISION"
COPY --from=build /src/nginx.conf /etc/nginx/nginx.conf
COPY --from=build /src/dist /srv/site
USER 101:101
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
    CMD ["curl", "-fsS", "-o", "/dev/null", "http://127.0.0.1:8080/healthz"]
ENTRYPOINT ["nginx"]
CMD ["-g", "daemon off;"]
