---
layout: page
title: 소개
permalink: /about/
description: "신재하(Jaeha Shin) — 백엔드, AI 추론 서빙, 에이전트 개발 도구를 만드는 프로덕트 엔지니어입니다."
---

## 신재하 (Jaeha Shin)

**Product Engineer · Backend & AI/AX**

제품의 성능, 운영, 협업 병목을 반복 가능한 구조로 바꾸는 엔지니어입니다. API, 데이터·메시징, 인프라, 인공지능(AI) 추론 서빙의 경계를 두지 않고 오래 버티는 구조와 측정 가능한 결과를 만드는 일에 집중합니다. 배운 내용과 시행착오를 개인 위키에 정리하고, 검증된 기록을 기술 블로그와 오픈소스 도구로 옮기고 있습니다.

---

## 주요 관심사와 경험

### 멀티테넌트 백엔드와 대용량 처리
- 공통 모듈과 테넌트별 정책을 분리한 Spring Boot 멀티모듈 백엔드 설계·운영(공통 코드 수정 없이 복수 보험사 동일 플랫폼 운영)
- 운영 READ DB 기반 OCR 구간 지연(95%) 진단, 테넌트별 OCR 큐·고정 슬롯 격리와 DB 기반 가중치 라우팅 재설계
- Python FastAPI, AWS Lambda, `asyncio` 기반 40만 건 대량 FCM 푸시 발송 파이프라인 최적화(40만 토큰 드라이런 기준, 전처리·Lambda 호출 포함 70분에서 4분으로 단축)
- Django 150개 API를 FastAPI로 무중단 단계적 이전(인증·인가 API p95 200ms → 20ms, Locust 처리량 초당 500건 → 1,000건)

### VLM 학습과 GPU 추론 서빙
- 도메인 문서 데이터 수집·라벨링과 PaddleOCR-VL LoRA 파인튜닝(검증 150건 기준 필드 정확도 3–4% → 60%)
- BentoML을 GPU별 1:1 페어로 분리해 GPU 4장 부하 테스트 기준 추론 파이프라인 전체 처리량 개선(0.7 → 2.1 RPS)
- 복수 GPU 서버 라우팅, BentoML 워커 수 튜닝, 운영 문서 95만 장 단위 오분류 전수 분석과 원문 재생 검증

### 배포·관측·인프라 가용성
- GitHub Actions, Self-Hosted Runner, 사설 Registry 기반 Blue-Green 무중단 배포 파이프라인 구축(7개 프로젝트 확산)
- Prometheus, Grafana, Node/Blackbox Exporter, cAdvisor 기반 서버·큐·JVM·NFS 2층 관측 체계 구축 및 AWS 비용 35% 절감
- 공유 NFS 단일 장애 지점의 디렉터리 파일 1만 건 이상 누적 병목을 일자별 계층 로테이션·분할 압축으로 해소해, 약 2주에 1회 반복되던 서버 중단을 2026년 6월 이후 재발 0건으로 안정화

### AI 개발 도구와 에이전트 하네스(AX)
- 여러 AI 코딩 에이전트를 격리된 `git worktree`에서 병렬 실행하고 diff·hunk 단위로 검토해 승인하는 데스크톱 IDE [Dojang](https://github.com/JaehaSS/dojang) 개발
- 마크다운 개인 위키를 링크 그래프, 증분 임베딩 벡터, SQLite FTS5 하이브리드 검색으로 컴파일해 에이전트 세션에 자동 주입하는 지식 파이프라인 운영

---

## 경력

- **에임스 (AIMS)** · Backend Developer (2025.01–현재)
  - B2B 보험 청구 서류 자동 판독·입력 플랫폼의 Spring Boot 백엔드, VLM 학습·평가, GPU 추론 서빙, 배포·모니터링 담당
- **프리딕션 (Prediction)** · Backend Developer → Backend Team Lead (2022.10–2024.10)
  - 에듀테크 서비스 '큐비'(회원 130만, MAU 70만, 피크 600 TPS) 백엔드 코어 설계·운영 및 백엔드 팀 리드

---

## 기술 스택

| 영역 | 기술 |
|---|---|
| **Backend** | Python, Java, FastAPI, Django, Spring Boot, JPA/Hibernate |
| **Data & Messaging** | MySQL, MariaDB, Redis, OpenSearch, RabbitMQ, Polars |
| **Infra & Observability** | AWS, GCP, Docker, Terraform, GitHub Actions, Prometheus, Grafana, cAdvisor |
| **AI & Serving** | vLLM, BentoML, PaddleOCR-VL, LoRA |
| **AX & Desktop** | Rust, Tauri, React, TypeScript, MCP |

---

## 연락처

- **GitHub**: [github.com/JaehaSS](https://github.com/JaehaSS)
- **Email**: [tkdgkwogk@gmail.com](mailto:tkdgkwogk@gmail.com)
- **RSS**: [feed.xml]({{ '/feed.xml' | relative_url }})
