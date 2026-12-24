# Analogy bank (original worlds for InnovaticT topics)

Each world grows step by step. Check every row against current docs before use.

## Entra ID / identity: "Society gate"
| Story | Tech |
|---|---|
| Society ka register, har flat ka naam | Directory (Entra ID tenant) |
| Gate pe guard ID card dekhta hai | Authentication |
| Card + phone pe OTP | MFA |
| Guard decide karta hai kaun pool tak ja sakta hai | Authorization / roles |
| Raat 11 ke baad bahar wale allowed nahi, unknown car = rok do | Conditional Access |
| Ek card se gym, pool, clubhouse sab | Single sign-on |
| Guest pass, din khatam to expire | B2B guest access / access reviews |

## Cross-tenant migration: "Joint family ka ghar shift"
| Story | Tech |
|---|---|
| Purana ghar, naya ghar | Source and target tenant |
| Saamaan ki list banao | Discovery / inventory |
| Har kamre ka label | User and site mapping |
| Pehle sofa, phir baaki | Pre-stage (bulk copy) |
| Shift wale din bacha hua saaman | Delta / cutover |
| Dakiya ko naya address | Domain move, mail routing |
| Rishtedaar purane address pe aa gaye | Old links, redirects |

## SharePoint vs OneDrive vs Teams: "Ghar ki almari"
| Story | Tech |
|---|---|
| Meri personal almari | OneDrive |
| Ghar ka common store room | SharePoint site |
| Family WhatsApp group jahan sab baat hoti hai | Teams |
| Group mein bheji photo asal mein store room mein rakhi | Teams files live in SharePoint |
| Store room ki chaabi kis kis ke paas | Permissions |

## Copilot: "Naya intern"
Smart intern → only sees files you can see (permissions) → reads mail, chats, docs (Microsoft Graph) → oversharing problem (open store room) → labels on almirahs (sensitivity labels) → manager reviews his work (human in the loop).

## Load balancer / scaling: "Shaadi ka khana" (original alternative to a food stall)
One halwai → bigger kadhai (vertical) → more halwais (horizontal) → caterer manager sends guests to free counters (load balancer) → token at counter (queue) → separate counter for sweets (microservice).

## DNS: "Phone ki contact list"
Name → number (DNS record) → asking a neighbour who knows (resolver) → caching in memory (TTL) → wrong number saved (DNS poisoning).
