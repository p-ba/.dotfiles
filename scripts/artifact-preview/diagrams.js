/* Keep the source visible if rendering fails or JavaScript is disabled. */
(async () => {
  const dark = matchMedia("(prefers-color-scheme: dark)").matches;
  for (const [index, figure] of [...document.querySelectorAll("figure.diagram")].entries()) {
    const source = figure.querySelector("pre").textContent;
    const scratch = document.createElement("div");
    figure.append(scratch);
    try {
      mermaid.initialize({
        startOnLoad: false,
        securityLevel: "strict",
        suppressErrorRendering: true,
        theme: dark ? "dark" : "default",
      });
      const { svg } = await mermaid.render(`artifactory-diagram-${index}`, source, scratch);
      const drawing = document.createElement("div");
      drawing.innerHTML = svg;
      figure.replaceChildren(drawing);
    } catch (error) {
      const message = document.createElement("p");
      message.setAttribute("role", "alert");
      message.textContent = `Could not render Mermaid: ${error.message || error}`;
      figure.prepend(message);
    } finally {
      scratch.remove();
    }
  }
})();
