export const dynamic = 'force-dynamic'

export async function GET() {
  try {
    const server = process.env.NEXT_PUBLIC_SERVER_URL || 'http://localhost:8000'
    const resp = await fetch(`${server}/api/inventory`, { 
      cache: 'no-store',
      headers: {
        'Content-Type': 'application/json'
      }
    })
    
    if (!resp.ok) {
      throw new Error(`HTTP error! status: ${resp.status}`)
    }
    
    const data = await resp.json()
    return Response.json(data)
  } catch (error) {
    console.error('Error fetching inventory:', error)
    return Response.json([], { status: 500 })
  }
}

export async function POST(request: Request) {
  try {
    const server = process.env.NEXT_PUBLIC_SERVER_URL || 'http://localhost:8000'
    const body = await request.json()
    const resp = await fetch(`${server}/api/inventory`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    })
    
    if (!resp.ok) {
      throw new Error(`HTTP error! status: ${resp.status}`)
    }
    
    const data = await resp.json()
    return Response.json(data)
  } catch (error) {
    console.error('Error creating inventory item:', error)
    return Response.json({ error: 'Failed to create item' }, { status: 500 })
  }
}
