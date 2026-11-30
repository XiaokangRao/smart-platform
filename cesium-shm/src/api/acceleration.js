
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

/**
 * 获取指定节点的三轴加速度数据
 * @param {Object} params
 * @param {number} params.minutes 查询最近多少分钟
 * @param {string} params.node 传感器节点编号
 * @param {number} params.limit 返回记录限制
 */
export async function getAcceleration({
  minutes = 15,
  node = '1',
  limit = 2000,
} = {}) {
  const url = new URL(`${API_BASE_URL}/api/acceleration`)

  url.searchParams.set('minutes', String(minutes))
  url.searchParams.set('node', node)
  url.searchParams.set('limit', String(limit))

  const response = await fetch(url)

  if (!response.ok) {
    const message = await response.text()
    throw new Error(`API 请求失败 (${response.status}): ${message}`)
  }

  return response.json()
}
