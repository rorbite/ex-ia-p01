describe("Full E2E Flow", () => {
  beforeEach(() => {
    cy.cleanThemes();
  });

  it("creates a theme, manages channels, collects news, and views summary", () => {
    // Themes page — should be empty
    cy.visit("/themes");
    cy.contains("No themes yet").should("be.visible");

    // Create a new theme
    cy.contains("+ New Theme").click();
    cy.url().should("include", "/themes/new");
    cy.get("#name").type("E2E Test Theme");
    cy.get("#description").type("Automated E2E test theme");
    cy.contains("Create Theme").click();

    // Redirected to theme detail
    cy.url().should("match", /\/themes\/\d+/);
    cy.contains("E2E Test Theme").should("be.visible");
    cy.contains("Automated E2E test theme").should("be.visible");

    // Seed default channels
    cy.visit("/channels");
    cy.contains("Seed Defaults").click();
    cy.contains("Google", { timeout: 10000 }).should("be.visible");

    // Navigate back to the theme detail
    cy.visit("/themes");
    cy.contains("E2E Test Theme").click();
    cy.url().should("match", /\/themes\/\d+/);

    // Switch to channels tab and associate a channel
    // Use regex to match tab button text (starts with "Channels") to avoid
    // matching other buttons that might contain "Channel" in their text.
    cy.contains("button", /^Channels/).click();
    cy.contains("Available Channels").should("be.visible");
    cy.contains("+ Add").first().click();
    cy.get("button").contains("Remove").should("exist");

    // Mock collect news (external APIs are not available in test env)
    cy.intercept("POST", "/api/themes/*/collect", {
      statusCode: 200,
      body: [
        {
          id: 999,
          title: "E2E Test News Article",
          url: "https://example.com/news/1",
          source: "google",
          published_at: new Date().toISOString(),
          content: "Test news article collected during E2E testing.",
          raw_data: null,
          collected_at: new Date().toISOString(),
          theme_id: 1,
          channel_id: 1,
        },
      ],
    }).as("collectNews");

    // Switch to news tab — use regex ^News to avoid matching "Collect News" button
    cy.contains("button", /^News/).click();
    cy.contains("Collect News").click();
    cy.wait("@collectNews");
    cy.contains("E2E Test News Article").should("be.visible");

    // Mock summarize (LLM is not available in test env)
    cy.intercept("POST", "/api/themes/*/summarize", {
      statusCode: 200,
      body: {
        id: 999,
        text: "E2E automated summary of collected news articles about the test theme.",
        created_at: new Date().toISOString(),
        theme_id: 1,
        news_item_ids: [999],
      },
    }).as("summarize");

    // Generate summary
    cy.contains("Generate Summary").click();
    cy.wait("@summarize");

    // Switch to summaries tab and verify
    cy.contains("button", /^Summaries/).click();
    cy.contains("E2E automated summary").should("be.visible");
    cy.contains("Based on 1 news items").should("be.visible");

    // Back to themes list — verify theme exists
    cy.visit("/themes");
    cy.contains("E2E Test Theme").should("be.visible");

    // Delete the theme
    cy.contains("Delete").click();
    cy.contains("No themes yet").should("be.visible");
  });

  it("navigates between pages using the sidebar/links", () => {
    cy.visit("/themes");
    cy.contains("Themes").should("be.visible");

    cy.visit("/channels");
    cy.contains("Channels").should("be.visible");
  });
});
