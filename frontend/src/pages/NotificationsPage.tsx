import { useEffect, useState } from "react";
import api from "../api/client";

type Notification = {
  id: string;
  actor_id: number;
  actor_username?: string | null;
  type: "like" | "comment" | "follow";
  post_id?: number;
  created_at: string;
};

export default function NotificationsPage() {
  const [notifications, setNotifications] = useState<Notification[]>([]);

  useEffect(() => {
    api.get("/notifications").then((response) => setNotifications(response.data));
  }, []);

  return (
    <main className="container notifications-layout">
      <section className="card">
        <div className="section-heading">
          <span className="eyebrow">Активность</span>
          <h1>Уведомления</h1>
        </div>
        {!notifications.length && <p className="empty-state">Уведомлений пока нет</p>}
      </section>
      {notifications.map((n) => (
        <article key={n.id} className="card notification-item">
          <p>
            Пользователь @{n.actor_username ?? `user-${n.actor_id}`} выполнил действие: <b>{n.type}</b>
            {n.post_id ? ` (пост ${n.post_id})` : ""}
          </p>
          <small>{new Date(n.created_at).toLocaleString()}</small>
        </article>
      ))}
    </main>
  );
}
