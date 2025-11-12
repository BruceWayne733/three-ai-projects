import Head from "next/head";
import Link from "next/link";
import { getPostBySlug, getPostSlugs } from "../../src/posts";

export default function PostPage({ post }) {
  return (
    <>
      <Head>
        <title>{post.title}</title>
        <meta name="description" content={post.description || post.title} />
      </Head>
      <main className="container">
        <article>
          <header className="post-header">
            <h1>{post.title}</h1>
            {post.date ? <time>{post.date}</time> : null}
          </header>
          <section
            className="post-body"
            dangerouslySetInnerHTML={{ __html: post.content }}
          />
        </article>
        <nav className="back-link">
          <Link href="/">← Back to all posts</Link>
        </nav>
      </main>
    </>
  );
}

export async function getStaticProps({ params }) {
  const post = getPostBySlug(params.slug);
  return {
    props: {
      post,
    },
  };
}

export async function getStaticPaths() {
  const slugs = getPostSlugs();
  return {
    paths: slugs.map((slug) => ({
      params: { slug: slug.replace(/\.md$/, "") },
    })),
    fallback: false,
  };
}

