Cypress.Commands.add("cleanThemes", () => {
  cy.request("GET", "/api/themes").then((res) => {
    (res.body as { id: number }[]).forEach((theme) => {
      cy.request("DELETE", `/api/themes/${theme.id}`);
    });
  });
});

declare global {
  namespace Cypress {
    interface Chainable {
      cleanThemes(): Chainable<void>;
    }
  }
}
