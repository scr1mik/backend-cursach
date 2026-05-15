import { FormEvent, useEffect, useState } from "react";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function ProfilePage() {
  const { user, refreshMe } = useAuth();
  const [fullName, setFullName] = useState("");
  const [bio, setBio] = useState("");
  const [followers, setFollowers] = useState<{ id: number; username: string }[]>([]);
  const [following, setFollowing] = useState<{ id: number; username: string }[]>([]);
  const [targetUsername, setTargetUsername] = useState("");
  const [photoFile, setPhotoFile] = useState<File | null>(null);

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

  useEffect(() => {
    if (!user) return;
    setFullName(user.full_name ?? "");
    setBio(user.bio ?? "");
    api.get(`/users/${user.id}/followers`).then((r) => setFollowers(r.data));
    api.get(`/users/${user.id}/following`).then((r) => setFollowing(r.data));
  }, [user]);

  const updateProfile = async (e: FormEvent) => {
    e.preventDefault();
    await api.put("/users/me", { full_name: fullName, bio });
    await refreshMe();
  };

  const follow = async () => {
    if (!targetUsername.trim()) return;
    await api.post(`/users/by-username/${encodeURIComponent(targetUsername.trim())}/follow`);
    if (user) {
      const { data } = await api.get(`/users/${user.id}/following`);
      setFollowing(data);
    }
    setTargetUsername("");
  };

  const uploadPhoto = async () => {
    if (!photoFile) return;
    const image_base64 = await fileToBase64(photoFile);
    await api.post("/users/me/photo", { image_base64, image_mime_type: photoFile.type });
    setPhotoFile(null);
    await refreshMe();
  };

  return (
    <main className="container profile-layout">
      <section className="card profile-summary">
        <div className="profile-top">
          {user?.profile_image_url ? (
            <img src={user.profile_image_url} alt="profile" className="profile-image" />
          ) : (
            <div className="profile-image profile-placeholder" aria-hidden="true">
              {user?.username.slice(0, 1).toUpperCase()}
            </div>
          )}
          <div>
            <span className="eyebrow">Профиль</span>
            <h1>{user?.full_name || user?.username}</h1>
            <p className="muted">@{user?.username}</p>
          </div>
        </div>
        <div className="profile-stats">
          <div>
            <strong>{followers.length}</strong>
            <span>Подписчики</span>
          </div>
          <div>
            <strong>{following.length}</strong>
            <span>Подписки</span>
          </div>
        </div>
        <p className="profile-email">{user?.email}</p>
      </section>

      <section className="card profile-editor">
        <div className="section-heading">
          <h2>Данные профиля</h2>
        </div>
        <form onSubmit={updateProfile} className="form">
          <label>
            Полное имя
            <input value={fullName} onChange={(e) => setFullName(e.target.value)} placeholder="Полное имя" />
          </label>
          <label>
            О себе
            <textarea value={bio} onChange={(e) => setBio(e.target.value)} placeholder="О себе" />
          </label>
          <button type="submit">Сохранить</button>
        </form>

        <div className="divider" />

        <h3>Фото профиля</h3>
        <div className="form-inline">
          <input type="file" accept="image/*" onChange={(e) => setPhotoFile(e.target.files?.[0] ?? null)} />
          <button onClick={uploadPhoto}>Загрузить фото</button>
        </div>

        <h3>Подписка по username</h3>
        <div className="form-inline">
          <input
            value={targetUsername}
            onChange={(e) => setTargetUsername(e.target.value)}
            placeholder="username пользователя"
          />
          <button onClick={follow}>Подписаться</button>
        </div>
      </section>

      <section className="card list-card">
        <h2>Подписчики</h2>
        {followers.length ? (
          followers.map((f) => (
            <p key={f.id} className="person-row">
              @{f.username}
            </p>
          ))
        ) : (
          <p className="muted">Пока пусто</p>
        )}
      </section>

      <section className="card list-card">
        <h2>Подписки</h2>
        {following.length ? (
          following.map((f) => (
            <p key={f.id} className="person-row">
              @{f.username}
            </p>
          ))
        ) : (
          <p className="muted">Пока пусто</p>
        )}
      </section>
    </main>
  );
}
