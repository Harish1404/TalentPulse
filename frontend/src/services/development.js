import { get, post, put } from './axios_instances.js'

const SVC = 'development'

export const listPlans = (params) => get(SVC, '/plans', params)
export const getPlan = (id) => get(SVC, `/plans/${id}`)
export const createPlan = (data) => post(SVC, '/plans', data)
export const updatePlan = (id, data) => put(SVC, `/plans/${id}`, data)
export const listGoals = (params) => get(SVC, '/goals', params)
export const createGoal = (data) => post(SVC, '/goals', data)
export const updateGoal = (id, data) => put(SVC, `/goals/${id}`, data)
