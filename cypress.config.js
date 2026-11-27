const { defineConfig } = require('cypress');

module.exports = defineConfig({
  e2e: {
    baseUrl: 'http://localhost:8501',
    defaultCommandTimeout: 10000,
    supportFile: false,
    scrollBehavior: 'center',
  },
});
