import Link from "next/link";
import Head from "next/head";
import { getAllPosts } from "../src/posts";

export default function Home({ posts }) {
  return (
    <>
      <Head>
        <title>Tech Articles</title>
        <meta
          name="description"
          content="Generated technical articles ready for demo."
        />
      </Head>
      <main className="container">
        <header>
          <h1>Tech Articles</h1>
          <p>Browse the generated blog posts prepared for the demo.</p>
          <p>
            <Link href="/upload">Need to generate new posts? Upload a titles file →</Link>
          </p>
        </header>
        <ul className="post-list">
          {posts.map((post) => (
            <li key={post.slug}>
              <Link href={`/posts/${post.slug}`}>
                <span className="post-title">{post.title}</span>
              </Link>
              {post.date ? <time>{post.date}</time> : null}
              {post.description ? (
                <p className="post-description">{post.description}</p>
              ) : null}
            </li>
          ))}
        </ul>
      </main>
    </>
  );
}

export async function getStaticProps() {
  const posts = getAllPosts();
  return {
    props: {
      posts,
    },
  };
}

