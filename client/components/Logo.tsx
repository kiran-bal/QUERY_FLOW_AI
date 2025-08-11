import Link from 'next/link'

interface LogoProps {
  size?: 'sm' | 'md' | 'lg'
  className?: string
  clickable?: boolean
}

export default function Logo({ size = 'md', className = '', clickable = true }: LogoProps) {
  const sizeClasses = {
    sm: 'w-6 h-6',
    md: 'w-8 h-8',
    lg: 'w-12 h-12'
  }

  const logoContent = (
    <div className={`flex items-center gap-2 ${className}`}>
      <div className={`${sizeClasses[size]} relative`}>
        {/* Main circle */}
        <div className="w-full h-full bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center shadow-lg">
          {/* Inner design */}
          <div className="w-3/4 h-3/4 bg-white/10 rounded-full flex items-center justify-center">
            <div className="w-1/2 h-1/2 bg-white/20 rounded-full"></div>
          </div>
        </div>
        {/* Decorative elements */}
        <div className="absolute -top-1 -right-1 w-3 h-3 bg-green-400 rounded-full opacity-80"></div>
        <div className="absolute -bottom-1 -left-1 w-2 h-2 bg-yellow-400 rounded-full opacity-80"></div>
      </div>
      <span className="font-bold text-white text-lg tracking-tight">QueryFlow</span>
    </div>
  )

  if (clickable) {
    return (
      <Link href="/" className="hover:opacity-80 transition-opacity duration-200">
        {logoContent}
      </Link>
    )
  }

  return logoContent
}
