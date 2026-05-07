import { get } from './axios_instances.js'

const SVC = 'analytics'

export const getDashboard = () => get(SVC, '/dashboard')
export const getAttritionRisk = () => get(SVC, '/attrition-risk')
export const getHighPotential = () => get(SVC, '/high-potential')
export const getTeamPerformance = (managerId) => get(SVC, `/team-performance/${managerId}`)
