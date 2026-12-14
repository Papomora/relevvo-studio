import { NextResponse } from 'next/server'

// Comentarios de las parrillas (Upstash Redis vía REST, sin dependencias).
// Variables: las que crea la integración de Vercel (KV_* o UPSTASH_REDIS_*).
// Opcional: COMENTARIOS_CLAVE = clave de Relevvo para resolver / borrar.
export const dynamic = 'force-dynamic'

const URL_ = process.env.KV_REST_API_URL || process.env.UPSTASH_REDIS_REST_URL
const TOKEN = process.env.KV_REST_API_TOKEN || process.env.UPSTASH_REDIS_REST_TOKEN
const CLAVE = process.env.COMENTARIOS_CLAVE
const SALAS = new Set(['crusso-diciembre-2026'])

async function redis(cmd: (string | number)[]) {
  if (!URL_ || !TOKEN) throw new Error('sin-redis')
  const r = await fetch(URL_, {
    method: 'POST',
    headers: { Authorization: `Bearer ${TOKEN}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(cmd),
    cache: 'no-store',
  })
  const j = await r.json()
  if (j.error) throw new Error(j.error)
  return j.result
}

const esAdmin = (req: Request) => !!CLAVE && req.headers.get('x-clave') === CLAVE
const key = (sala: string) => `comentarios:${sala}`
const bad = (m: string, s = 400) => NextResponse.json({ error: m }, { status: s })

export async function GET(req: Request) {
  const sala = new URL(req.url).searchParams.get('sala') || ''
  if (!SALAS.has(sala)) return bad('sala')
  try {
    const flat: string[] = (await redis(['HGETALL', key(sala)])) || []
    const items = []
    for (let i = 0; i < flat.length; i += 2) {
      try { items.push({ id: flat[i], ...JSON.parse(flat[i + 1]) }) } catch {}
    }
    items.sort((a, b) => a.ts - b.ts)
    return NextResponse.json({ items, admin: esAdmin(req) })
  } catch {
    return bad('no disponible', 503)
  }
}

export async function POST(req: Request) {
  let b: any
  try { b = await req.json() } catch { return bad('json') }
  if (!SALAS.has(b?.sala)) return bad('sala')
  const text = String(b.text || '').trim().slice(0, 2000)
  const nm = String(b.nm || '').trim().slice(0, 60)
  const d = String(b.d || '').slice(0, 20)
  if (!text || !nm || !d) return bad('faltan datos')
  if (b.web) return NextResponse.json({ ok: true }) // honeypot
  try {
    const ip = (req.headers.get('x-forwarded-for') || 'x').split(',')[0].trim()
    const rl = `rl:${ip}`
    const n = await redis(['INCR', rl])
    if (n === 1) await redis(['EXPIRE', rl, 60])
    if (n > 8) return bad('demasiados comentarios, espera un minuto', 429)
    const id = `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`
    const doc = { d, text, nm, ts: Date.now(), done: false }
    await redis(['HSET', key(b.sala), id, JSON.stringify(doc)])
    return NextResponse.json({ ok: true, item: { id, ...doc } })
  } catch {
    return bad('no disponible', 503)
  }
}

export async function PATCH(req: Request) {
  if (!esAdmin(req)) return bad('clave', 401)
  const b = await req.json().catch(() => null)
  if (!b || !SALAS.has(b.sala) || !b.id) return bad('datos')
  const cur = await redis(['HGET', key(b.sala), b.id])
  if (!cur) return bad('no existe', 404)
  const doc = JSON.parse(cur)
  doc.done = !!b.done
  await redis(['HSET', key(b.sala), b.id, JSON.stringify(doc)])
  return NextResponse.json({ ok: true })
}

export async function DELETE(req: Request) {
  if (!esAdmin(req)) return bad('clave', 401)
  const b = await req.json().catch(() => null)
  if (!b || !SALAS.has(b.sala) || !b.id) return bad('datos')
  await redis(['HDEL', key(b.sala), b.id])
  return NextResponse.json({ ok: true })
}
