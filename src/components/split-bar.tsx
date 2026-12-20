import { useState } from "react";
import { useI18n } from "@/lib/i18n";
import { formatKzt, quote } from "@/lib/money";

export function SplitBar({ pay, fee }: { pay: number; fee: number }) {
  const guide = Math.max(pay - fee, 0);
  const guidePct = pay > 0 ? (guide / pay) * 100 : 88;
  const feePct = pay > 0 ? (fee / pay) * 100 : 12;

  return (
    <div className="flex h-3 overflow-hidden rounded-full bg-surface-2" role="img">
      <div className="bg-moss" style={{ width: `${guidePct}%` }} />
      <div className="bg-copper" style={{ width: `${feePct}%` }} />
    </div>
  );
}

export function SplitCalc() {
  const { t } = useI18n();
  const [price, setPrice] = useState(45000);
  const [people, setPeople] = useState(2);
  const numbers = quote(price, people);

  return (
    <section className="rounded-2xl border border-line bg-bg p-5">
      <h2 className="text-3xl text-fg">{t.calcTitle}</h2>
      <p className="mt-2 text-sm leading-relaxed text-cream">{t.calcHint}</p>

      <label className="mt-5 block text-sm text-muted">
        <span className="flex items-center justify-between gap-3">
          {t.calcPrice}
          <span className="tabular-nums text-fg">{formatKzt(price)}</span>
        </span>
        <input
          type="range"
          min={15000}
          max={120000}
          step={1000}
          value={price}
          onChange={(event) => setPrice(Number(event.target.value))}
          className="gm-range"
          aria-valuemin={15000}
          aria-valuemax={120000}
          aria-valuenow={price}
        />
      </label>
      <label className="mt-2 block text-sm text-muted">
        <span className="flex items-center justify-between gap-3">
          {t.bookingPeople}
          <span className="tabular-nums text-fg">{people}</span>
        </span>
        <input
          type="range"
          min={1}
          max={8}
          step={1}
          value={people}
          onChange={(event) => setPeople(Number(event.target.value))}
          className="gm-range"
          aria-valuemin={1}
          aria-valuemax={8}
          aria-valuenow={people}
        />
      </label>

      <div className="mt-4">
        <SplitBar pay={numbers.pay} fee={numbers.fee} />
        <div className="mt-2 flex justify-between text-xs text-muted">
          <span className="text-moss">{t.feeGuide}</span>
          <span className="text-copper">{t.feePlatform}</span>
        </div>
      </div>

      <dl className="mt-4 grid grid-cols-3 gap-2 text-sm">
        <div>
          <dt className="text-muted">{t.bookingPay}</dt>
          <dd className="mt-1 tabular-nums text-fg">{formatKzt(numbers.pay)}</dd>
        </div>
        <div>
          <dt className="text-muted">{t.bookingFee}</dt>
          <dd className="mt-1 tabular-nums text-copper">{formatKzt(numbers.fee)}</dd>
        </div>
        <div>
          <dt className="text-muted">{t.bookingPayout}</dt>
          <dd className="mt-1 tabular-nums text-fg">{formatKzt(numbers.payout)}</dd>
        </div>
      </dl>
    </section>
  );
}
