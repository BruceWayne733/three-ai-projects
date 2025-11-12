import { IncomingForm } from "formidable";
import fs from "node:fs/promises";
import path from "node:path";

import { generateFromTitles } from "../../lib/generator";

export const config = {
  api: {
    bodyParser: false,
  },
};

async function parseUpload(req) {
  const form = new IncomingForm();
  return new Promise((resolve, reject) => {
    form.parse(req, (err, fields, files) => {
      if (err) {
        reject(err);
        return;
      }
      resolve({ fields, files });
    });
  });
}

export default async function handler(req, res) {
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    res.status(405).json({ error: "Method Not Allowed" });
    return;
  }

  if (process.env.VERCEL) {
    res
      .status(503)
      .json({
        error:
          "Server-side generation is disabled on Vercel. Please run the upload flow locally and commit the generated posts.",
      });
    return;
  }

  try {
    const { files, fields } = await parseUpload(req);
    const file = files?.titles;

    if (!file) {
      res.status(400).json({ error: "No file provided. Expected field name 'titles'." });
      return;
    }

    const filePath = Array.isArray(file) ? file[0].filepath : file.filepath;
    const extraPrompt = typeof fields?.extraPrompt === "string" ? fields.extraPrompt : "";
    const temperature = Number(fields?.temperature ?? 0.4) || 0.4;
    const maxTokens = Number(fields?.maxTokens ?? 1500) || 1500;

    const buffer = await fs.readFile(filePath);
    const text = buffer.toString("utf-8");

    const created = await generateFromTitles({
      titlesText: text,
      extraPrompt,
      temperature,
      maxTokens,
      delayMs: 0,
    });

    res.status(200).json({
      message: `Generated ${created.length} articles.`,
      created: created.map((post) => ({
        title: post.title,
        slug: post.slug,
        path: path.relative(process.cwd(), post.path),
      })),
    });
  } catch (error) {
    console.error("Generation failed:", error);
    res.status(500).json({ error: error.message || "Unknown error" });
  }
}

