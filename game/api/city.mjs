// Город по IP для счётчика посещений. Сам IP не читается и нигде не сохраняется.
export function GET(r) {
  let c = '';
  try { c = decodeURIComponent(r.headers.get('x-vercel-ip-city') || ''); } catch {}
  return Response.json({ c }, { headers: { 'cache-control': 'no-store' } });
}
