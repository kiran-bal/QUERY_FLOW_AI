export const dynamic = 'force-dynamic'

const server = process.env.NEXT_PUBLIC_SERVER_URL || 'http://localhost:8000'

export async function GET() {
  const resp = await fetch(`${server}/api/sources`, { cache: 'no-store' })
  const data = await resp.json()
  return Response.json(data)
}

export async function POST(req: Request) {
  const body = await req.json()
  const resp = await fetch(`${server}/api/sources`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
  const data = await resp.json()
  return Response.json(data)
}



