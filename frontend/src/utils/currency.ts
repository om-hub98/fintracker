export const DEFAULT_CURRENCY = 'INR';

/** Format a monetary amount using the Indian locale for INR and en-US otherwise. */
export function formatCurrency(
  amount: number | string,
  currency: string = DEFAULT_CURRENCY
): string {
  const code = (currency || DEFAULT_CURRENCY).toUpperCase();
  const locale = code === 'INR' ? 'en-IN' : 'en-US';
  const numericAmount = Number(amount);

  return new Intl.NumberFormat(locale, {
    style: 'currency',
    currency: code,
  }).format(Number.isFinite(numericAmount) ? numericAmount : 0);
}
