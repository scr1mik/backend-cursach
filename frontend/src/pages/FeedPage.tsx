import { FormEvent, useEffect, useState } from "react";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";

type Post = {
  id: number;
  author_id: number;
  author_username: string;
  author_profile_image_url?: string | null;
  content: string;
  image_url?: string | null;
  created_at: string;
  likes_count: number;
};

type Comment = {
  id: number;
  content: string;
  author_id: number;
  author_username: string;
};

export default function FeedPage() {
  const { user } = useAuth();
  const [posts, setPosts] = useState<Post[]>([]);
  const [postContent, setPostContent] = useState("");
  const [postImage, setPostImage] = useState<File | null>(null);
  const [commentMap, setCommentMap] = useState<Record<number, Comment[]>>({});
  const [commentInput, setCommentInput] = useState<Record<number, string>>({});
  const [error, setError] = useState("");

  const fileToBase64 = (file: File) =>
    new Promise<string>((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => {
        const result = String(reader.result ?? "");
        const payload = result.split(",")[1];
        if (!payload) {
          reject(new Error("Failed to convert image"));
          return;
        }
        resolve(payload);
      };
      reader.onerror = reject;
      reader.readAsDataURL(file);
    });

  const loadPosts = async () => {
    const { data } = await api.get("/posts");
    setPosts(data);
  };

  useEffect(() => {
    loadPosts();
  }, []);

  const createPost = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    if (!postContent.trim()) return;
    let image_base64: string | undefined;
    let image_mime_type: string | undefined;
    if (postImage) {
      image_base64 = await fileToBase64(postImage);
      image_mime_type = postImage.type;
    }
    await api.post("/posts", { content: postContent, image_base64, image_mime_type });
    setPostContent("");
    setPostImage(null);
    await loadPosts();
  };

  const likePost = async (postId: number) => {
    setError("");
    await api.post(`/posts/${postId}/like`);
    await loadPosts();
  };

  const loadComments = async (postId: number) => {
    const { data } = await api.get(`/posts/${postId}/comments`);
    setCommentMap((prev) => ({ ...prev, [postId]: data }));
  };

  const addComment = async (postId: number) => {
    setError("");
    const content = commentInput[postId];
    if (!content?.trim()) return;
    await api.post(`/posts/${postId}/comments`, { content });
    setCommentInput((prev) => ({ ...prev, [postId]: "" }));
    await loadComments(postId);
  };

  const deletePost = async (postId: number) => {
    setError("");
    try {
      await api.delete(`/posts/${postId}`);
      setCommentMap((prev) => {
        const next = { ...prev };
        delete next[postId];
        return next;
      });
      await loadPosts();
    } catch {
      setError("Не удалось удалить пост");
    }
  };

  const deleteComment = async (postId: number, commentId: number) => {
    setError("");
    try {
      await api.delete(`/comments/${commentId}`);
      await loadComments(postId);
    } catch {
      setError("Не удалось удалить комментарий");
    }
  };

  return (
    <main className="container feed-layout">
      <section className="card composer-card">
        <div className="section-heading">
          <span className="eyebrow">Лента</span>
          <h1>Посты</h1>
        </div>
        <form onSubmit={createPost} className="form">
          <textarea
            className="composer-textarea"
            value={postContent}
            onChange={(e) => setPostContent(e.target.value)}
            placeholder="Что у вас нового?"
          />
          <div className="composer-actions">
            <input type="file" accept="image/*" onChange={(e) => setPostImage(e.target.files?.[0] ?? null)} />
            <button type="submit">Опубликовать</button>
          </div>
        </form>
        {error && <p className="error">{error}</p>}
      </section>

      {posts.map((post) => (
        <article key={post.id} className="card post-card">
          <header className="post-header">
            {post.author_profile_image_url ? (
              <img src={post.author_profile_image_url} alt="" className="avatar avatar-image" aria-hidden="true" />
            ) : (
              <div className="avatar" aria-hidden="true">
                {post.author_username.slice(0, 1).toUpperCase()}
              </div>
            )}
            <div>
              <strong>@{post.author_username}</strong>
              <small>{new Date(post.created_at).toLocaleString()}</small>
            </div>
          </header>
          <p className="post-content">{post.content}</p>
          {post.image_url && <img src={post.image_url} alt="post" className="post-image" />}
          <div className="post-actions">
            <button className="secondary-button" onClick={() => likePost(post.id)}>
              Лайк ({post.likes_count})
            </button>
            <button className="secondary-button" onClick={() => loadComments(post.id)}>
              Комментарии
            </button>
            {user?.id === post.author_id && (
              <button className="danger-button" onClick={() => deletePost(post.id)}>
                Удалить пост
              </button>
            )}
          </div>

          <div className="form-inline">
            <input
              value={commentInput[post.id] ?? ""}
              onChange={(e) => setCommentInput((prev) => ({ ...prev, [post.id]: e.target.value }))}
              placeholder="Написать комментарий"
            />
            <button onClick={() => addComment(post.id)}>Отправить</button>
          </div>

          {commentMap[post.id]?.map((comment) => (
            <div key={comment.id} className="comment">
              <p>
                <b>@{comment.author_username}</b> {comment.content}
              </p>
              {user?.id === comment.author_id && (
                <button className="inline-danger" onClick={() => deleteComment(post.id, comment.id)}>
                  Удалить
                </button>
              )}
            </div>
          ))}
        </article>
      ))}
    </main>
  );
}
