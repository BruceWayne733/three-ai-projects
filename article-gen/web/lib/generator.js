import fs from "node:fs";
import path from "node:path";

const PERPLEXITY_ENDPOINT = "https://api.perplexity.ai/chat/completions";
const DEFAULT_MODEL = "sonar";

const DEFAULT_SYSTEM_PROMPT = `
You are an experienced senior software engineer and technical writer.
Write thorough, practical, and well-structured blog articles for
intermediate developers. Always use Markdown, include an engaging
introduction, clear section headings, illustrative code samples when
relevant, and a concise conclusion with actionable takeaways.
`.trim();

const OUTPUT_DIR = path.join(process.cwd(), "..", "blog");

function parseSpecs(rawText) {
  const lines = rawText.split(/\r?\n/g);
  const specs = [];
  for (const rawLine of lines) {
    const line = rawLine.trim();
    if (!line || line.startsWith("#")) continue;
    if (line.includes("|")) {
      const [title, guidance] = line.split("|", 2);
      specs.push({ title: title.trim(), guidance: guidance.trim() });
    } else {
      specs.push({ title: line, guidance: "" });
    }
  }
  return specs;
}

function slugify(title) {
  return (
    title
      .toLowerCase()
      .replace(/[^\w\s-]/g, "")
      .replace(/[\s_-]+/g, "-")
      .replace(/^-+|-+$/g, "") || "article"
  );
}

function renderPrompt(spec, extraPrompt = "") {
  const guidance = spec.guidance || "Use best judgement for scope.";
  const extra = extraPrompt.trim();
  const instructions = [
    `Title: ${spec.title}`,
    `Context: ${guidance}`,
  ];
  if (extra) instructions.push(`Additional instructions: ${extra}`);
  instructions.push(
    [
      "Deliver a complete Markdown article (no frontmatter) with:",
      "- A short summary bullet list after the introduction.",
      "- At least three section headings.",
      "- Code snippets labelled with languages when applicable.",
      "- A conclusion with practical next steps.",
    ].join("\n")
  );
  return instructions.join("\n\n");
}

async function callPerplexity({ prompt, model, temperature, maxTokens, apiKey }) {
  const response = await fetch(PERPLEXITY_ENDPOINT, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${apiKey}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      model,
      messages: [
        { role: "system", content: DEFAULT_SYSTEM_PROMPT },
        { role: "user", content: prompt },
      ],
      temperature,
      max_tokens: maxTokens,
    }),
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(`Perplexity API error ${response.status}: ${errorText}`);
  }

  const data = await response.json();
  const content =
    data?.choices?.[0]?.message?.content ??
    (() => {
      throw new Error(`Unexpected response format: ${JSON.stringify(data)}`);
    })();

  return content;
}

function saveArticle(spec, content) {
  const slug = slugify(spec.title);
  const fileName = `${slug}.md`;
  const header = [
    "---",
    `title: "${spec.title.replace(/"/g, '\\"')}"`,
    `description: "${
      spec.guidance
        ? spec.guidance.replace(/"/g, '\\"')
        : "Generated via Perplexity PRO API."
    }"`,
    `date: "${new Date().toISOString().slice(0, 10)}"`,
    "tags: []",
    "---",
    "",
  ].join("\n");

  fs.mkdirSync(OUTPUT_DIR, { recursive: true });
  const fullPath = path.join(OUTPUT_DIR, fileName);
  fs.writeFileSync(fullPath, `${header}${content.trim()}\n`, { encoding: "utf-8" });
  return { slug, path: fullPath };
}

export async function generateFromTitles({
  titlesText,
  extraPrompt = "",
  temperature = 0.4,
  maxTokens = 1500,
  model = DEFAULT_MODEL,
  delayMs = 1000,
  apiKey = process.env.PERPLEXITY_API_KEY,
}) {
  if (!apiKey) {
    throw new Error("PERPLEXITY_API_KEY is not configured.");
  }

  const specs = parseSpecs(titlesText);
  if (!specs.length) {
    throw new Error("No titles found in uploaded file.");
  }

  const created = [];
  for (const [index, spec] of specs.entries()) {
    const prompt = renderPrompt(spec, extraPrompt);
    const article = await callPerplexity({
      prompt,
      model,
      temperature,
      maxTokens,
      apiKey,
    });
    const saved = saveArticle(spec, article);
    created.push({ ...saved, title: spec.title });
    if (delayMs > 0 && index < specs.length - 1) {
      await new Promise((resolve) => setTimeout(resolve, delayMs));
    }
  }

  return created;
}

export function parseTitlesPreview(rawText) {
  return parseSpecs(rawText).map((spec) => ({
    title: spec.title,
    guidance: spec.guidance,
  }));
}

