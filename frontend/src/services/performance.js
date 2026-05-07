import { get, post, put } from './axios_instances.js'

const SVC = 'performance'

export const listReviews = (params) => get(SVC, '/', params)
export const getReview = (id) => get(SVC, `/${id}`)
export const createReview = (data) => post(SVC, '/', data)
export const updateReview = (id, data) => put(SVC, `/${id}`, data)
export const getReviewsSummary = () => get(SVC, '/summary')
