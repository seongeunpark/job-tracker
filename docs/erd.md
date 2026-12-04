# ERD

```mermaid
erDiagram
    users ||--o{ applications : "지원한다"
    jobs ||--o{ applications : "지원받는다"

    jobs {
        int id PK
        varchar company
        varchar position
        date deadline
    }

    users {
        int id PK
        varchar email UK
        varchar password_hash
    }

    applications {
        int id PK
        int user_id FK
        int job_id FK
        varchar status
        date applied_date "nullable"     
    }
```

- applications: (user_id, job_id)는 함께 UNIQUE (같은 사람이 같은 공고에 지원 기록 1개)
- 현재 구현: jobs / 4주차: users / 5주차: applications