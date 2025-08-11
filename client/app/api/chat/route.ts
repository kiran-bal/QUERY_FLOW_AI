export const dynamic = 'force-dynamic'

export async function POST(req: Request) {
  const server = process.env.NEXT_PUBLIC_SERVER_URL || 'http://localhost:8000'
  const init = { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: await req.text() }
  const resp = await fetch(`${server}/api/chat`, init)
  return new Response(resp.body, { status: 200, headers: { 'Content-Type': 'text/event-stream' } })
}



