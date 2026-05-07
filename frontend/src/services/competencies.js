import { get, post, put } from './axios_instances.js'

const SVC = 'competencies'

export const listCompetencies = (params) => get(SVC, '/', params)
export const createCompetency = (data) => post(SVC, '/', data)
export const getEmployeeCompetencies = (empId) => get(SVC, `/employee/${empId}`)
export const upsertEmployeeCompetency = (empId, data) => post(SVC, `/employee/${empId}`, data)
export const getCompetencyGaps = (params) => get(SVC, '/gaps', params)
export const getCategories = () => get(SVC, '/categories')
