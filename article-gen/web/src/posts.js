import fs from "node:fs";
import path from "node:path";

import matter from "gray-matter";
import { marked } from "marked";

const postsDirectory = path.join(process.cwd(), "..", "blog");

export function getPostSlugs() {
  return fs.existsSync(postsDirectory)
    ? fs.readdirSync(postsDirectory).filter((file) => file.endsWith(".md"))
    : [];
}

export function getPostBySlug(slug) {
  const normalizedSlug = slug.replace(/\.md$/, "");
  const fullPath = path.join(postsDirectory, `${normalizedSlug}.md`);
  const fileContents = fs.readFileSync(fullPath, "utf-8");

  const { data, content } = matter(fileContents);
  const html = marked.parse(content);

  return {
    slug: normalizedSlug,
    title: data.title || normalizedSlug,
    description: data.description || "",
    date: data.date || "",
    content: html,
  };
}

export function getAllPosts() {
  const slugs = getPostSlugs();
  const posts = slugs.map((slug) => getPostBySlug(slug));

  return posts.sort((a, b) => {
    if (!a.date) return 1;
    if (!b.date) return -1;
    return a.date > b.date ? -1 : 1;
  });
}

