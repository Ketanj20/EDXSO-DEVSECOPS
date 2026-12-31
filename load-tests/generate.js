
import http from 'k6/http';
import { check, sleep } from 'k6';
import encoding from 'k6/encoding';

export const options = {
  scenarios: {
    fifty_users: {
      executor: 'ramping-vus',
      startVUs: 0,
      stages: [
      { duration: '30s', target: 10 },
      { duration: '1m', target: 50 },
      { duration: '30s', target: 0 },
      ],
    },
  },
  thresholds: {
    http_req_failed: ['rate<0.05'],
    http_req_duration: ['p(95)<4000'],
  },
};

const BASE_URL =
  __ENV.BASE_URL || 'http://host.docker.internal:8000';

const USERNAME = __ENV.TEST_USERNAME || 'alice';
const PASSWORD = __ENV.TEST_PASSWORD;

if (!PASSWORD) {
  throw new Error('TEST_PASSWORD is required');
}

const auth = encoding.b64encode(
  `${USERNAME}:${PASSWORD}`
);

export default function () {
  const response = http.get(
    `${BASE_URL}/api/credits`,
    {
      headers: {
        Authorization: `Basic ${auth}`,
      },
      tags: {
        endpoint: 'credits',
      },
      timeout: '35s',
    }
  );

  check(response, {
  'status is 200': (r) => r.status === 200,

  'response contains available credits': (r) => {
    if (r.status !== 200 || !r.body) {
      return false;
    }

    try {
      const data = JSON.parse(r.body);
      return data.available !== undefined;
    } catch (error) {
      return false;
    }
  },
});

  
}
