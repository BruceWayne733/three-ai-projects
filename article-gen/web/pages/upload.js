import { useState } from "react";
import Head from "next/head";
import Link from "next/link";

export default function UploadPage() {
  const [status, setStatus] = useState("idle");
  const [message, setMessage] = useState("");
  const [created, setCreated] = useState([]);

  async function handleSubmit(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const fileInput = form.elements.titles;
    if (!fileInput?.files?.length) {
      setMessage("Please choose a titles.txt file first.");
      setStatus("error");
      return;
    }

    const formData = new FormData(form);

    try {
      setStatus("submitting");
      setMessage("Generating articles…");
      setCreated([]);
      const response = await fetch("/api/generate", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || "Generation failed.");
      }

      setStatus("success");
      setMessage(data.message);
      setCreated(data.created || []);
      form.reset();
    } catch (error) {
      setStatus("error");
      setMessage(error.message);
    }
  }

  return (
    <>
      <Head>
        <title>Upload Titles</title>
      </Head>
      <main className="container">
        <header>
          <h1>Upload Titles</h1>
          <p>Upload a newline-separated list of titles to generate blogs instantly.</p>
          <p>
            <Link href="/">← Back to articles</Link>
          </p>
        </header>

        <form className="upload-form" onSubmit={handleSubmit}>
          <label htmlFor="titles">Titles file (.txt)</label>
          <input id="titles" name="titles" type="file" accept=".txt" required />

          <label htmlFor="extraPrompt">Extra prompt (optional)</label>
          <textarea id="extraPrompt" name="extraPrompt" rows={3} placeholder="Any additional instructions for every article." />

          <div className="button-row">
            <button type="submit" disabled={status === "submitting"}>
              {status === "submitting" ? "Processing…" : "Generate Articles"}
            </button>
          </div>
        </form>

        {message ? <p className={`status status-${status}`}>{message}</p> : null}

        {created.length ? (
          <section className="results">
            <h2>Generated</h2>
            <ul>
              {created.map((post) => (
                <li key={post.slug}>
                  <code>{post.slug}</code> – {post.title}
                </li>
              ))}
            </ul>
          </section>
        ) : null}
      </main>
    </>
  );
}

