import { describe, expect, it } from 'vitest';
import { dopWorkerEarned, mainWorkerEarned } from './moneySplit';

describe('booking payout previews', () => {
  it('reserves the fixed worker payment before allocating the service pool', () => {
    const workers = [
      { workerId: 'percent', percent: 30 },
      { workerId: 'fixed', payType: 'fixed', fixedAmount: 600 },
    ];
    const service = { masterPayType: 'fixed', masterPayValue: 600 };

    expect(mainWorkerEarned(1000, service, workers, 'fixed')).toBe(600);
    expect(mainWorkerEarned(1000, service, workers, 'percent')).toBe(400);
  });

  it('keeps rounded additional service payments within its price', () => {
    const workers = [{ percent: 50 }, { percent: 50 }];
    expect(workers.map(worker => dopWorkerEarned(1001, worker, workers))).toEqual([501, 500]);
  });
});
