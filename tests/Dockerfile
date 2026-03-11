FROM cypress/base:24.14.0

WORKDIR /e2e

COPY package.json ./
RUN npm install

COPY . .

CMD ["sh", "-c", "npx wait-on http-get://frontend:3000/api/health --timeout 120000 && npx cypress run"]
