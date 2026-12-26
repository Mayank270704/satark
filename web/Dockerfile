FROM node:22-slim AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
# The browser calls the API directly, so its address is fixed when the site is built.
ARG NEXT_PUBLIC_API_URL=http://localhost:8000
RUN npm run build

FROM node:22-slim
WORKDIR /app
COPY --from=build /app/.next/standalone ./
COPY --from=build /app/.next/static ./.next/static
USER node
ENV HOSTNAME=0.0.0.0
EXPOSE 3000
CMD ["node", "server.js"]
