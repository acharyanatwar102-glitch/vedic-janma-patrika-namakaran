// Offline quick-pick list so common birthplaces work instantly (city-centre coordinates, rounded).
export type Place = { label: string; latitude: number; longitude: number; timezone: string | null };
const IN = "Asia/Kolkata";
const raw: [string, string, number, number, string][] = [
  ["Delhi", "Delhi, India", 28.61, 77.21, IN], ["Mumbai", "Maharashtra, India", 19.08, 72.88, IN],
  ["Kolkata", "West Bengal, India", 22.57, 88.36, IN], ["Chennai", "Tamil Nadu, India", 13.08, 80.27, IN],
  ["Bengaluru", "Karnataka, India", 12.97, 77.59, IN], ["Hyderabad", "Telangana, India", 17.39, 78.49, IN],
  ["Ahmedabad", "Gujarat, India", 23.02, 72.57, IN], ["Pune", "Maharashtra, India", 18.52, 73.86, IN],
  ["Jaipur", "Rajasthan, India", 26.91, 75.79, IN], ["Lucknow", "Uttar Pradesh, India", 26.85, 80.95, IN],
  ["Kanpur", "Uttar Pradesh, India", 26.45, 80.35, IN], ["Nagpur", "Maharashtra, India", 21.15, 79.09, IN],
  ["Indore", "Madhya Pradesh, India", 22.72, 75.86, IN], ["Bhopal", "Madhya Pradesh, India", 23.26, 77.41, IN],
  ["Patna", "Bihar, India", 25.59, 85.14, IN], ["Vadodara", "Gujarat, India", 22.31, 73.18, IN],
  ["Surat", "Gujarat, India", 21.17, 72.83, IN], ["Visakhapatnam", "Andhra Pradesh, India", 17.69, 83.22, IN],
  ["Ludhiana", "Punjab, India", 30.9, 75.86, IN], ["Agra", "Uttar Pradesh, India", 27.18, 78.01, IN],
  ["Varanasi", "Uttar Pradesh, India", 25.32, 82.97, IN], ["Nashik", "Maharashtra, India", 19.99, 73.79, IN],
  ["Rajkot", "Gujarat, India", 22.3, 70.8, IN], ["Meerut", "Uttar Pradesh, India", 28.98, 77.71, IN],
  ["Amritsar", "Punjab, India", 31.63, 74.87, IN], ["Chandigarh", "Chandigarh, India", 30.73, 76.78, IN],
  ["Coimbatore", "Tamil Nadu, India", 11.02, 76.96, IN], ["Kochi", "Kerala, India", 9.93, 76.27, IN],
  ["Thiruvananthapuram", "Kerala, India", 8.52, 76.94, IN], ["Madurai", "Tamil Nadu, India", 9.92, 78.12, IN],
  ["Mysuru", "Karnataka, India", 12.3, 76.64, IN], ["Bhubaneswar", "Odisha, India", 20.3, 85.82, IN],
  ["Guwahati", "Assam, India", 26.14, 91.74, IN], ["Ranchi", "Jharkhand, India", 23.34, 85.31, IN],
  ["Raipur", "Chhattisgarh, India", 21.25, 81.63, IN], ["Dehradun", "Uttarakhand, India", 30.32, 78.03, IN],
  ["Haridwar", "Uttarakhand, India", 29.95, 78.16, IN], ["Ujjain", "Madhya Pradesh, India", 23.18, 75.78, IN],
  ["Prayagraj", "Uttar Pradesh, India", 25.44, 81.85, IN], ["Gorakhpur", "Uttar Pradesh, India", 26.76, 83.37, IN],
  ["Jodhpur", "Rajasthan, India", 26.24, 73.02, IN], ["Udaipur", "Rajasthan, India", 24.59, 73.71, IN],
  ["Srinagar", "Jammu & Kashmir, India", 34.08, 74.8, IN], ["Jammu", "Jammu & Kashmir, India", 32.73, 74.86, IN],
  ["Shimla", "Himachal Pradesh, India", 31.1, 77.17, IN], ["Panaji", "Goa, India", 15.5, 73.83, IN],
  ["Mangaluru", "Karnataka, India", 12.91, 74.86, IN], ["Vijayawada", "Andhra Pradesh, India", 16.51, 80.65, IN],
  ["Tirupati", "Andhra Pradesh, India", 13.63, 79.42, IN], ["Jabalpur", "Madhya Pradesh, India", 23.18, 79.99, IN],
  ["Gwalior", "Madhya Pradesh, India", 26.22, 78.18, IN], ["Mathura", "Uttar Pradesh, India", 27.49, 77.67, IN],
  ["Noida", "Uttar Pradesh, India", 28.54, 77.39, IN], ["Gurugram", "Haryana, India", 28.46, 77.03, IN],
  ["Faridabad", "Haryana, India", 28.41, 77.31, IN], ["Ghaziabad", "Uttar Pradesh, India", 28.67, 77.45, IN],
  ["Bareilly", "Uttar Pradesh, India", 28.37, 79.43, IN], ["Jamshedpur", "Jharkhand, India", 22.8, 86.2, IN],
  ["Siliguri", "West Bengal, India", 26.73, 88.43, IN], ["Thane", "Maharashtra, India", 19.22, 72.98, IN],
  ["Kolhapur", "Maharashtra, India", 16.7, 74.24, IN], ["Puducherry", "Puducherry, India", 11.93, 79.83, IN],
  ["Kathmandu", "Nepal", 27.72, 85.32, "Asia/Kathmandu"], ["Dhaka", "Bangladesh", 23.81, 90.41, "Asia/Dhaka"],
  ["Karachi", "Pakistan", 24.86, 67.01, "Asia/Karachi"], ["Colombo", "Sri Lanka", 6.93, 79.86, "Asia/Colombo"],
  ["Dubai", "United Arab Emirates", 25.2, 55.27, "Asia/Dubai"], ["Doha", "Qatar", 25.29, 51.53, "Asia/Qatar"],
  ["Riyadh", "Saudi Arabia", 24.71, 46.68, "Asia/Riyadh"], ["Singapore", "Singapore", 1.35, 103.82, "Asia/Singapore"],
  ["Kuala Lumpur", "Malaysia", 3.14, 101.69, "Asia/Kuala_Lumpur"], ["London", "United Kingdom", 51.51, -0.13, "Europe/London"],
  ["New York", "USA", 40.71, -74.01, "America/New_York"], ["Los Angeles", "USA", 34.05, -118.24, "America/Los_Angeles"],
  ["San Francisco", "USA", 37.77, -122.42, "America/Los_Angeles"], ["Chicago", "USA", 41.88, -87.63, "America/Chicago"],
  ["Houston", "USA", 29.76, -95.37, "America/Chicago"], ["Toronto", "Canada", 43.65, -79.38, "America/Toronto"],
  ["Sydney", "Australia", -33.87, 151.21, "Australia/Sydney"], ["Melbourne", "Australia", -37.81, 144.96, "Australia/Melbourne"],
  ["Auckland", "New Zealand", -36.85, 174.76, "Pacific/Auckland"], ["Johannesburg", "South Africa", -26.2, 28.05, "Africa/Johannesburg"],
  ["Nairobi", "Kenya", -1.29, 36.82, "Africa/Nairobi"], ["Port Louis", "Mauritius", -20.16, 57.5, "Indian/Mauritius"],
];
export const CITIES: Place[] = raw.map(([n, r, la, lo, tz]) => ({ label: `${n}, ${r}`, latitude: la, longitude: lo, timezone: tz }));
export function searchCities(q: string, max = 6): Place[] {
  const s = q.trim().toLowerCase(); if (s.length < 2) return [];
  const starts = CITIES.filter((c) => c.label.toLowerCase().startsWith(s));
  const has = CITIES.filter((c) => !starts.includes(c) && c.label.toLowerCase().includes(s));
  return [...starts, ...has].slice(0, max);
}
