10.25.23:30
.gitignore 中 */ 与 */* 的区别

12.02.01:25
HTTP 协议本身没有规定 URL 最大长度，但服务器参数如 Nginx 的 `large_client_header_buffers`、Apache 的 `LimitRequestLine`、Tomcat 的 `maxHttpHeaderSize` 等都会影响请求头大小
`GET` （安全[^1]、幂等[^2]、可缓存、可书签，适合查询/过滤条件）通常把参数放在 URL 的查询串中，因此容易受 URL 长度限制以及浏览器、服务器、代理等中间设备的限制
`POST` （非安全、非幂等，适合创建、修改或不宜放在 URL 中的数据）通常把业务数据放在请求体中，URL 只保留路径和必要查询参数，因此更适合传输较长的过滤条件
URL 过长可能导致 `414 Request-URI Too Long`、`400 Bad Request`、`431 Request Header Fields Too Large` 等问题

[^1]:HTTP 里的 *安全方法（safe method）* 指：客户端调用它，不应该改变服务器上的资源状态，如 `HEAD`、`OPTIONS`。浏览器、代理、爬虫、预取器等基础设施倾向于把 GET 当作“可安全重复、可缓存、可预取、可重试的只读请求”来处理，GET 不应产生业务副作用
[^2]:指同一个请求执行一次和执行多次，对服务器状态的影响一样。网络超时、代理重试、客户端自动重试时，幂等请求可以放心重试；非幂等请求重试可能导致重复下单、重复扣款（POST 也可以在设计上做成幂等，比如带“幂等键”）