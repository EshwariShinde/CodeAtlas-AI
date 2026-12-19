import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import rehypeHighlight from 'rehype-highlight'
import 'highlight.js/styles/github-dark.css'

function CodeBlock({ children }) {
  const [copied, setCopied] = useState(false)

  const code = String(children?.props?.children ?? '').replace(/\n$/, '')
  const language = children?.props?.className || ''

  async function copyCode() {
    try {
      await navigator.clipboard.writeText(code)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch {
      setCopied(false)
    }
  }

  return (
    <div className="my-4 rounded-xl overflow-hidden border border-white/10 bg-[#08080d]">
      <div className="flex justify-between items-center px-4 py-2 border-b border-white/10">
        <span className="text-xs text-gray-400">
          {language.replace('language-', '') || 'Code'}
        </span>

        <button
          onClick={copyCode}
          className="text-xs text-violet-400 hover:text-white transition"
          type="button"
        >
          {copied ? '✓ Copied' : 'Copy code'}
        </button>
      </div>

      <pre className="p-4 overflow-x-auto text-sm leading-6">
        {children}
      </pre>
    </div>
  )
}

function App() {
  const [repoUrl, setRepoUrl] = useState('')
  const [question, setQuestion] = useState('')
  const [connected, setConnected] = useState(false)
  const [repo, setRepo] = useState(null)
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [ingestion, setIngestion] = useState(null)

  const API = 'http://127.0.0.1:8000'

  async function connectRepository(e) {
    e.preventDefault()

    setLoading(true)
    setError('')
    setRepo(null)
    setConnected(false)
    setIngestion(null)

    try {
      const response = await fetch(
        `${API}/repository?url=${encodeURIComponent(repoUrl)}`
      )

      const data = await response.json()

      if (!response.ok || data.error) {
        throw new Error(data.error || 'Could not connect to repository.')
      }

      setRepo(data)

      const ingestionResponse = await fetch(
        `${API}/repository/ingest?url=${encodeURIComponent(repoUrl)}`,
        { method: 'POST' }
      )

      const ingestionData = await ingestionResponse.json()

      if (!ingestionResponse.ok || ingestionData.error) {
        throw new Error(
          ingestionData.error || 'Repository ingestion failed.'
        )
      }

      setIngestion(ingestionData)
      setConnected(true)
      setMessages([])

    } catch (err) {
      setError(err.message || 'Backend connection failed.')
    } finally {
      setLoading(false)
    }
  }

  async function askQuestion(e) {
    e.preventDefault()

    if (!question.trim() || !repo || !connected) return

    const userQuestion = question.trim()
    const repository = `${repo.owner}/${repo.name}`

    setMessages((prev) => [
      ...prev,
      { role: 'user', text: userQuestion }
    ])

    setQuestion('')
    setLoading(true)
    setError('')

    try {
      const params = new URLSearchParams({
        question: userQuestion,
        repository
      })

      const response = await fetch(
        `${API}/ask?${params.toString()}`
      )

      const data = await response.json()

      if (!response.ok || data.error) {
        throw new Error(
          data.detail || data.error || 'Could not get an answer.'
        )
      }

      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: data.answer || 'No answer received.',
          sources: data.sources || [],
          codeSnippets: data.code_snippets || [],
        },
      ])

    } catch (err) {
      setError(err.message || 'Something went wrong.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-[#09090f] text-white flex">

      {/* SIDEBAR */}

      <aside className="w-64 min-h-screen border-r border-white/10 bg-[#0d0d16] p-6 hidden md:flex flex-col">

        <div className="flex items-center gap-3 mb-12">
          <div className="w-10 h-10 rounded-xl bg-violet-600 flex items-center justify-center text-xl font-bold">
            C
          </div>

          <div>
            <h1 className="text-lg font-bold tracking-wide">CodeAtlas</h1>
            <p className="text-xs text-violet-400">AI Repository Explorer</p>
          </div>
        </div>

        <p className="text-xs uppercase tracking-widest text-gray-500 mb-4">
          Workspace
        </p>

        <div className="bg-violet-500/10 border border-violet-500/20 rounded-xl p-3 flex items-center gap-3">
          <span className="text-violet-400">⌘</span>
          <span className="text-sm text-violet-200">Repository Explorer</span>
        </div>

        <div className="mt-8">
          <p className="text-xs uppercase tracking-widest text-gray-500 mb-4">
            Tools
          </p>

          <div className="space-y-4 text-sm text-gray-400">
            <p>◈ Code Analysis</p>
            <p>⌕ Bug Detective</p>
            <p>▤ Documentation</p>
          </div>
        </div>

        <div className="mt-auto border border-white/10 rounded-xl p-4">
          <div className="flex items-center gap-2 mb-2">
            <span className="w-2 h-2 rounded-full bg-green-400"></span>
            <span className="text-sm text-gray-300">Backend API</span>
          </div>

          <p className="text-xs text-gray-500">http://127.0.0.1:8000</p>
        </div>

      </aside>

      {/* MAIN CONTENT */}

      <main className="flex-1 min-w-0">

        <header className="h-16 border-b border-white/10 flex items-center justify-between px-5 md:px-10">
          <div className="text-sm text-gray-400">
            Workspace <span className="mx-2">/</span>
            <span className="text-white">Repository Explorer</span>
          </div>

          <div className="text-xs px-3 py-2 rounded-full border border-green-500/20 bg-green-500/10 text-green-400">
            ● System ready
          </div>
        </header>

        <div className="max-w-5xl mx-auto px-5 md:px-10 py-12">

          {/* HERO */}

          <div className="mb-10">
            <p className="text-violet-400 text-sm font-medium mb-3">
              YOUR AI-POWERED CODE COMPANION
            </p>

            <h2 className="text-4xl md:text-5xl font-bold tracking-tight mb-4">
              Understand your code.
              <span className="block text-violet-400">
                Navigate your repository.
              </span>
            </h2>

            <p className="text-gray-400 max-w-2xl leading-7">
              Connect a GitHub repository and explore its codebase using
              AI-powered search and natural language questions.
            </p>
          </div>

          {/* REPOSITORY CONNECTION */}

          <section className="bg-[#11111c] border border-white/10 rounded-2xl p-6 mb-8 shadow-2xl shadow-black/20">

            <div className="flex items-center gap-3 mb-5">
              <div className="w-10 h-10 rounded-xl bg-violet-500/15 flex items-center justify-center text-xl">
                ⌘
              </div>

              <div>
                <h3 className="font-semibold">Connect a repository</h3>
                <p className="text-xs text-gray-500 mt-1">
                  Enter the URL of a public GitHub repository
                </p>
              </div>
            </div>

            <form
              onSubmit={connectRepository}
              className="flex flex-col sm:flex-row gap-3"
            >
              <input
                type="url"
                value={repoUrl}
                onChange={(e) => setRepoUrl(e.target.value)}
                placeholder="https://github.com/username/repository"
                required
                className="flex-1 min-w-0 bg-[#09090f] border border-white/10 rounded-xl px-4 py-3 text-sm outline-none focus:border-violet-500 transition"
              />

              <button
                type="submit"
                disabled={loading}
                className="bg-violet-600 hover:bg-violet-500 disabled:opacity-50 px-6 py-3 rounded-xl text-sm font-semibold transition"
              >
                {loading ? 'Analyzing Repository...' : 'Connect →'}
              </button>
            </form>

            {error && (
              <p className="text-red-400 text-sm mt-4">{error}</p>
            )}

            {connected && repo && (
              <div className="mt-5 p-4 rounded-xl bg-green-500/10 border border-green-500/20">

                <p className="text-green-400 text-sm font-semibold mb-2">
                  ✓ Repository connected and indexed!
                </p>

                <p className="text-white font-medium">{repo.name}</p>

                <p className="text-gray-400 text-sm mt-1">
                  {repo.description || 'No description available.'}
                </p>

                <div className="flex flex-wrap gap-5 mt-3 text-xs text-gray-400">
                  <span>Language: {repo.language || 'Unknown'}</span>
                  <span>★ {repo.stars ?? 0}</span>
                  <span>⑂ {repo.forks ?? 0}</span>
                </div>

                {ingestion && (
                  <div className="mt-4 pt-3 border-t border-green-500/20">
                    <p className="text-green-400 text-sm font-semibold">
                      AI Knowledge Base Ready
                    </p>

                    <p className="text-gray-300 text-xs mt-2">
                      Files processed: {ingestion.files_processed}
                    </p>

                    <p className="text-gray-300 text-xs mt-1">
                      Code chunks indexed: {ingestion.total_chunks_stored}
                    </p>

                    <p className="text-gray-400 text-xs mt-1">
                      Failed files: {ingestion.failed_files?.length ?? 0}
                    </p>
                  </div>
                )}

              </div>
            )}

          </section>

          {/* CHAT */}

          <section className="bg-[#11111c] border border-white/10 rounded-2xl overflow-hidden">

            <div className="p-6 border-b border-white/10 flex items-center justify-between">
              <div>
                <h3 className="font-semibold">Chat with your codebase</h3>
                <p className="text-xs text-gray-500 mt-1">
                  Ask questions and explore your code with AI
                </p>
              </div>

              <span className="text-violet-400 text-xl">✧</span>
            </div>

            <div className="p-6 space-y-5 min-h-56">

              {messages.length === 0 && (
                <div className="text-center py-8">
                  <div className="text-4xl text-violet-400 mb-4">✧</div>

                  <p className="text-gray-300 font-medium">
                    What would you like to understand?
                  </p>

                  <p className="text-gray-500 text-sm mt-2">
                    Start by asking a question about your repository.
                  </p>

                  <div className="flex flex-wrap justify-center gap-2 mt-6">
                    {[
                      'Explain the project structure',
                      'How does authentication work?',
                      'Find potential bugs',
                    ].map((item) => (
                      <button
                        key={item}
                        type="button"
                        onClick={() => setQuestion(item)}
                        className="text-xs text-gray-400 border border-white/10 rounded-full px-4 py-2 hover:border-violet-500 hover:text-white transition"
                      >
                        {item}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {messages.map((message, index) => (
                <div
                  key={index}
                  className={`rounded-xl p-4 ${
                    message.role === 'user'
                      ? 'bg-violet-600/15 border border-violet-500/20 ml-8'
                      : 'bg-[#09090f] border border-white/10 mr-4'
                  }`}
                >

                  <p className="text-xs text-violet-400 font-semibold mb-3">
                    {message.role === 'user' ? 'YOU' : 'CODEATLAS AI'}
                  </p>

                  {/* MARKDOWN ANSWER */}

                  <div className="text-sm text-gray-200 leading-7 break-words">

                    {message.role === 'assistant' ? (
                      <ReactMarkdown
                        remarkPlugins={[remarkGfm]}
                        rehypePlugins={[rehypeHighlight]}
                        components={{
                          h1: ({ children }) => (
                            <h1 className="text-2xl font-bold text-white mt-5 mb-3">
                              {children}
                            </h1>
                          ),
                          h2: ({ children }) => (
                            <h2 className="text-xl font-bold text-violet-300 mt-5 mb-3">
                              {children}
                            </h2>
                          ),
                          h3: ({ children }) => (
                            <h3 className="text-lg font-semibold text-white mt-4 mb-2">
                              {children}
                            </h3>
                          ),
                          p: ({ children }) => (
                            <p className="mb-3 leading-7">{children}</p>
                          ),
                          ul: ({ children }) => (
                            <ul className="list-disc pl-6 space-y-2 mb-4">
                              {children}
                            </ul>
                          ),
                          ol: ({ children }) => (
                            <ol className="list-decimal pl-6 space-y-2 mb-4">
                              {children}
                            </ol>
                          ),
                          li: ({ children }) => (
                            <li className="pl-1">{children}</li>
                          ),
                          strong: ({ children }) => (
                            <strong className="text-white font-semibold">
                              {children}
                            </strong>
                          ),
                          code: ({ children, className }) => (
                            <code className={`${className || ''} bg-violet-500/10 text-violet-300 px-1 rounded`}>
                              {children}
                            </code>
                          ),
                          pre: ({ children }) => (
                            <CodeBlock>{children}</CodeBlock>
                          ),
                          blockquote: ({ children }) => (
                            <blockquote className="border-l-2 border-violet-500 pl-4 text-gray-400 my-4">
                              {children}
                            </blockquote>
                          ),
                          table: ({ children }) => (
                            <div className="overflow-x-auto my-4">
                              <table className="w-full text-left border-collapse">
                                {children}
                              </table>
                            </div>
                          ),
                          th: ({ children }) => (
                            <th className="border border-white/10 bg-white/5 p-3 text-violet-300">
                              {children}
                            </th>
                          ),
                          td: ({ children }) => (
                            <td className="border border-white/10 p-3">
                              {children}
                            </td>
                          ),
                          hr: () => (
                            <hr className="border-white/10 my-5" />
                          ),
                        }}
                      >
                        {message.text}
                      </ReactMarkdown>
                    ) : (
                      <p className="whitespace-pre-wrap">{message.text}</p>
                    )}

                  </div>

                  {/* SOURCES */}

                  {message.sources?.length > 0 && (
                    <div className="mt-5 pt-4 border-t border-white/10">

                      <p className="text-xs text-gray-500 font-semibold mb-3">
                        SOURCE FILES
                      </p>

                      <div className="space-y-2">
                        {message.sources.map((source) => (
                          <div
                            key={source}
                            className="flex items-center gap-2 text-xs text-violet-300 break-all"
                          >
                            <span>▤</span>
                            <span>{source}</span>
                          </div>
                        ))}
                      </div>

                    </div>
                  )}

                  {/* RETRIEVED CODE */}

                  {message.codeSnippets?.length > 0 && (
                    <div className="mt-5 pt-4 border-t border-white/10">

                      <div className="flex items-center justify-between mb-4">
                        <p className="text-xs text-gray-400 font-semibold tracking-wide">
                          RETRIEVED CODE
                        </p>

                        <span className="text-xs text-violet-400">
                          {message.codeSnippets.length} snippets
                        </span>
                      </div>

                      <div className="space-y-4">

                        {message.codeSnippets.map((snippet, snippetIndex) => (
                          <div
                            key={`${snippet.file_path}-${snippet.chunk_index}-${snippetIndex}`}
                            className="rounded-xl overflow-hidden border border-white/10 bg-[#0d0d16]"
                          >

                            <div className="flex flex-wrap items-center justify-between gap-2 px-4 py-3 border-b border-white/10 bg-white/[0.03]">

                              <span className="text-xs text-gray-300 break-all">
                                ▤ {snippet.file_path}
                              </span>

                              <div className="flex items-center gap-3">
                                <span className="text-xs text-gray-500">
                                  Chunk #{snippet.chunk_index}
                                </span>

                                <span className="text-xs px-2 py-1 rounded-md bg-violet-500/10 text-violet-300 border border-violet-500/20">
                                  {snippet.start_line > 0 && snippet.end_line > 0
                                    ? `Lines ${snippet.start_line}–${snippet.end_line}`
                                    : 'Line numbers unavailable'}
                                </span>
                              </div>

                            </div>

                            <CodeBlock>
                              <code>{snippet.code}</code>
                            </CodeBlock>

                          </div>
                        ))}

                      </div>

                    </div>
                  )}

                </div>
              ))}

              {loading && (
                <p className="text-sm text-violet-400 animate-pulse">
                  CodeAtlas AI is thinking...
                </p>
              )}

            </div>

            {/* QUESTION INPUT */}

            <form
              onSubmit={askQuestion}
              className="p-5 border-t border-white/10 flex gap-3"
            >

              <input
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                placeholder="Ask anything about your code..."
                className="flex-1 min-w-0 bg-[#09090f] border border-white/10 rounded-xl px-4 py-3 text-sm outline-none focus:border-violet-500 transition"
              />

              <button
                type="submit"
                disabled={loading || !question.trim() || !connected}
                className="bg-violet-600 hover:bg-violet-500 disabled:opacity-40 px-5 rounded-xl font-semibold transition"
              >
                ↑
              </button>

            </form>

          </section>

          <p className="text-center text-xs text-gray-600 mt-8">
            CodeAtlas AI · Built to make understanding code easier.
          </p>

        </div>

      </main>

    </div>
  )
}

export default App