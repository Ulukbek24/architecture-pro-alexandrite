# Architecture Pro - Alexandrite

## Структура репозитория

```
architecture-pro-alexandrite/
├── Task1/                      # Анализ проблем и планирование
│   └── planning_analysis.md
├── Task2/                      # Мониторинг
│   └── monitoring_setup.md
├── Task3/                      # Трейсинг
│   ├── tracing_architecture.md
│   ├── README.md               # Инструкции по запуску
│   ├── k8s/                    # Kubernetes конфигурации
│   │   ├── jaeger.yaml
│   │   └── services.yaml
│   ├── service-a/              # Order Service (Python + OTel)
│   │   ├── app.py
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   └── service-b/              # Pricing Service (Python + OTel)
│       ├── app.py
│       ├── requirements.txt
│       └── Dockerfile
├── Task4/                      # Логирование
│   └── logging_architecture.md
├── Task5/                      # Кеширование
│   └── caching_architecture.md
└── README.md                   # Этот файл
```

## Задания

### Task 1: Анализ, идентификация проблем и решений

Анализ текущей архитектуры, выявление проблемных мест и разработка плана улучшений.

**Ключевые выводы:**
- Идентифицировано 13 проблем (критические, архитектурные, процессные)
- Предложено 10 инициатив для решения
- Топ-3 приоритета: Мониторинг, Трейсинг, Кеширование + DLQ

### Task 2: Мониторинг

Выбор подхода к мониторингу и определение метрик для отслеживания.

**Решение:**
- RED-подход для API сервисов
- USE-подход для инфраструктуры
- Prometheus + Grafana + AlertManager
- 20+ метрик с ярлыками и порогами

### Task 3: Трейсинг

Архитектурное решение по внедрению распределенного трейсинга.

**Решение:**
- OpenTelemetry для инструментации
- Jaeger для хранения и визуализации
- Propagation через RabbitMQ headers
- Практическая реализация с двумя сервисами

### Task 4: Логирование

Архитектурное решение по централизованному логированию.

**Решение:**
- ELK Stack (Elasticsearch + Logstash + Kibana + Filebeat)
- Structured JSON logging
- Политики хранения и безопасности
- Алерты на основе логов

### Task 5: Кеширование

Архитектурное решение по кешированию для ускорения MES.

**Решение:**
- Серверное кеширование с Redis
- Паттерн Cache-Aside
- Комбинированная инвалидация (TTL + Event-based)
- Sequence diagrams для read/write операций

## Запуск практической части (Task 3.1)

```bash
# 1. Перейти в директорию Task3
cd Task3

# 2. Запустить minikube (или другой K8s)
minikube start
eval $(minikube docker-env)

# 3. Собрать образы
docker build -t service-a:latest ./service-a
docker build -t service-b:latest ./service-b

# 4. Развернуть Jaeger и сервисы
kubectl apply -f k8s/jaeger.yaml
kubectl apply -f k8s/services.yaml

# 5. Дождаться готовности
kubectl wait --for=condition=ready pod -l app=jaeger --timeout=120s
kubectl wait --for=condition=ready pod -l app=service-a --timeout=120s

# 6. Сделать тестовый запрос
kubectl exec -it $(kubectl get pods -l app=service-a -o jsonpath='{.items[0].metadata.name}') -- wget -qO- http://service-a:8080

# 7. Открыть Jaeger UI
kubectl port-forward svc/simplest-query 16686:16686
# Открыть http://localhost:16686
```

## Технологический стек

- **Мониторинг:** Prometheus, Grafana, AlertManager
- **Трейсинг:** OpenTelemetry, Jaeger
- **Логирование:** ELK Stack (Elasticsearch, Logstash, Kibana, Filebeat)
- **Кеширование:** Redis
- **Инфраструктура:** Kubernetes, Docker, Yandex Cloud
- **Языки:** Python, Java (Spring Boot), C# (.NET)
