import { useState } from 'react';
import type { Service, Worker } from '../context/AppContext';

export interface AssignedWorkerDraft {
  id: string;
  percent: number | '';
  payType: 'percent' | 'fixed';
  fixedAmount?: number;
  // Только у новых назначений, пока процент не отредактирован вручную.
  profilePercent?: number | '';
}

export function newAssignment(worker: Pick<Worker, 'id' | 'defaultPercent'>): AssignedWorkerDraft {
  return { id: worker.id, payType: 'percent', percent: worker.defaultPercent, profilePercent: worker.defaultPercent };
}

export function editPercent(drafts: AssignedWorkerDraft[], id: string, value: string): AssignedWorkerDraft[] {
  const percent = value === '' ? '' : Math.min(100, Math.max(0, Number(value)));
  if (Number.isNaN(percent)) return drafts;
  return drafts.map(draft => draft.id === id ? { ...draft, percent, profilePercent: undefined } : draft);
}

export function assignmentPercents(
  drafts: AssignedWorkerDraft[],
  service: Pick<Service, 'category' | 'masterPayType' | 'masterPayValue' | 'isFixedMaster'> | undefined,
  kind: 'main' | 'additional',
): AssignedWorkerDraft[] {
  // У основной услуги процент задаёт общий фонд. Для нескольких мастеров
  // сервер делит его по весам из профилей. У допуслуг процент индивидуальный.
  const useRentalRate = service?.category.trim().toLowerCase() === 'аренда бокса'
    && !service.isFixedMaster && service.masterPayType === 'percent'
    && (kind === 'additional' || drafts.filter(d => d.payType === 'percent').length === 1);
  return drafts.map(draft => {
    if (draft.profilePercent === undefined || draft.payType === 'fixed') return draft;
    const percent = useRentalRate ? service.masterPayValue ?? draft.profilePercent : draft.profilePercent;
    return percent === draft.percent ? draft : { ...draft, percent };
  });
}

export function useWorkerAssignments(services: Service[], serviceId: string | undefined, kind: 'main' | 'additional') {
  const [drafts, setDrafts] = useState<AssignedWorkerDraft[]>([]);
  const service = drafts.length ? services.find(s => s.id === serviceId) : undefined;
  return [assignmentPercents(drafts, service, kind), setDrafts] as const;
}
