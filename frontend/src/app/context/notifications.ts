import type { Notification } from './AppContext';

type NotificationResponse = Omit<Notification, 'createdAt'> & { createdAt: string };

// Сохраняем ссылку при пустом обновлении, иначе опрос уведомлений
// перерисовывает всех потребителей общего контекста.
export function reconcileNotifications(current: Notification[], incoming: NotificationResponse[]) {
  if (current.length === incoming.length && incoming.every((next, index) => {
    const prev = current[index];
    return prev.id === next.id && prev.read === next.read && prev.message === next.message
      && prev.recipientId === next.recipientId && prev.recipientRole === next.recipientRole
      && prev.createdAt.getTime() === Date.parse(next.createdAt);
  })) return current;
  return incoming.map(item => ({ ...item, createdAt: new Date(item.createdAt) }));
}
