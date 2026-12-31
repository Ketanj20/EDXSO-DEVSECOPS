
Before 

running (2m00.8s), 00/50 VUs, 600 complete and 0 interrupted iterations
fifty_users ✓ [ 100% ] 50 VUs  2m0s


  █ THRESHOLDS 

    http_req_duration
    ✗ 'p(95)<1000' p(95)=10s

    http_req_failed
    ✗ 'rate<0.05' rate=100.00%


  █ TOTAL RESULTS 

    checks_total.......: 1200    9.934563/s
    checks_succeeded...: 0.00%   0 out of 1200
    checks_failed......: 100.00% 1200 out of 1200

    ✗ status is 200
      ↳  0% — ✓ 0 / ✗ 600
    ✗ response contains available credits
      ↳  0% — ✓ 0 / ✗ 600

    HTTP
    http_req_duration....: avg=9.92s  min=9.53s med=9.95s  max=10.03s p(90)=9.99s  p(95)=10s   
    http_req_failed......: 100.00% 600 out of 600
    http_reqs............: 600     4.967281/s

    EXECUTION
    iteration_duration...: avg=10.02s min=10s   med=10.01s max=10.32s p(90)=10.06s p(95)=10.14s
    iterations...........: 600     4.967281/s
    vus..................: 50      min=50         max=50
    vus_max..............: 50      min=50         max=50

    NETWORK
    data_received........: 0 B     0 B/s
    data_sent............: 79 kB   651 B/s




running (2m00.8s), 00/50 VUs, 600 complete and 0 interrupted iterations
fifty_users ✓ [ 100% ] 50 VUs  2m0s


AFTER


  █ THRESHOLDS 

    http_req_duration
    ✓ 'p(95)<4000' p(95)=1.63s

    http_req_failed
    ✓ 'rate<0.05' rate=0.00%


  █ TOTAL RESULTS 

    checks_total.......: 13584   111.310013/s
    checks_succeeded...: 100.00% 13584 out of 13584
    checks_failed......: 0.00%   0 out of 13584

    ✓ status is 200
    ✓ response contains available credits

    HTTP
    http_req_duration..............: avg=886.11ms min=102.64ms med=755.71ms max=5.28s p(90)=1.36s p(95)=1.63s
      { expected_response:true }...: avg=886.11ms min=102.64ms med=755.71ms max=5.28s p(90)=1.36s p(95)=1.63s
    http_req_failed................: 0.00%  0 out of 6792
    http_reqs......................: 6792   55.655007/s

    EXECUTION
    iteration_duration.............: avg=887.36ms min=103.03ms med=756.59ms max=5.36s p(90)=1.36s p(95)=1.63s
    iterations.....................: 6792   55.655007/s
    vus............................: 1      min=1         max=50
    vus_max........................: 50     min=50        max=50

    NETWORK
    data_received..................: 2.4 MB 20 kB/s
    data_sent......................: 802 kB 6.6 kB/s




running (2m02.0s), 00/50 VUs, 6792 complete and 0 interrupted iterations
default ✓ [======================================] 50 VUs  2m0s


    
