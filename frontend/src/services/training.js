import { get, post, put } from './axios_instances.js'

const SVC = 'training'

export const listTraining = (params) => get(SVC, '/', params)
export const getTraining = (id) => get(SVC, `/${id}`)
export const createTraining = (data) => post(SVC, '/', data)
export const updateTraining = (id, data) => put(SVC, `/${id}`, data)
export const getTrainingSummary = () => get(SVC, '/summary')
