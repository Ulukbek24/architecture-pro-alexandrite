# Task 3: Трейсинг с OpenTelemetry и Jaeger

Этот проект демонстрирует распределенный трейсинг между двумя микросервисами с использованием OpenTelemetry и Jaeger.

## Архитектура

```
┌─────────────┐     HTTP      ┌─────────────┐
│  Service A  │──────────────▶│  Service B  │
│   (Order)   │               │  (Pricing)  │
└──────┬──────┘               └──────┬──────┘
       │                             │
       │ OTLP (gRPC)                 │ OTLP (gRPC)
       │                             │
       └──────────────┬──────────────┘
                      │
                      ▼
              ┌──────────────┐
              │    Jaeger    │
              │  (Tracing)   │
              └──────────────┘
```

## Сервисы

### Service A (Order Service)
- **Порт:** 8080
- **Эндпоинты:**
  - `GET /` - Создание заказа и вызов сервиса расчета цены
  - `GET /health` - Health check

### Service B (Pricing Service)
- **Порт:** 8080
- **Эндпоинты:**
  - `GET /calculate-price` - Расчет стоимости изделия
  - `GET /health` - Health check

## Запуск в Kubernetes

### Предварительные требования
- Docker
- Kubernetes (minikube, kind, или другой)
- kubectl

### Шаги запуска

1. **Запустите Kubernetes кластер (если используете minikube):**
   ```bash
   minikube start
   eval $(minikube docker-env)
   ```

2. **Соберите Docker образы:**
   ```bash
   # Из корневой директории Task3
   docker build -t service-a:latest ./service-a
   docker build -t service-b:latest ./service-b
   ```

3. **Разверните Jaeger:**
   ```bash
   kubectl apply -f k8s/jaeger.yaml
   ```

4. **Дождитесь готовности Jaeger:**
   ```bash
   kubectl wait --for=condition=ready pod -l app=jaeger --timeout=120s
   ```

5. **Разверните сервисы:**
   ```bash
   kubectl apply -f k8s/services.yaml
   ```

6. **Дождитесь готовности сервисов:**
   ```bash
   kubectl wait --for=condition=ready pod -l app=service-a --timeout=120s
   kubectl wait --for=condition=ready pod -l app=service-b --timeout=120s
   ```

### Тестирование

1. **Сделайте запрос к Service A:**
   ```bash
   kubectl exec -it $(kubectl get pods -l app=service-a -o jsonpath='{.items[0].metadata.name}') -- wget -qO- http://service-a:8080
   ```

   Или через port-forward:
   ```bash
   kubectl port-forward svc/service-a 8080:8080 &
   curl http://localhost:8080
   ```

2. **Откройте Jaeger UI:**
   ```bash
   kubectl port-forward svc/simplest-query 16686:16686
   ```
   Затем откройте в браузере: http://localhost:16686

3. **Найдите трейсы:**
   - Выберите сервис "order-service" в выпадающем списке
   - Нажмите "Find Traces"
   - Кликните на трейс для просмотра деталей

## Пример трейса

После выполнения запроса в Jaeger вы увидите трейс с такой структурой:

```
order-service: GET /
├── create-order
│   ├── validate-order
│   ├── call-pricing-service
│   │   └── pricing-service: GET /calculate-price
│   │       └── calculate-jewelry-price
│   │           ├── load-3d-model
│   │           ├── analyze-materials
│   │           └── compute-final-price
│   └── complete-order
```

## Атрибуты в трейсах

Каждый span содержит бизнес-атрибуты:

**Order Service:**
- `order.id` - ID заказа
- `customer.id` - ID клиента
- `order.type` - Тип заказа
- `order.status` - Статус заказа

**Pricing Service:**
- `model.polygon_count` - Количество полигонов
- `model.complexity` - Сложность модели
- `material.type` - Тип материала
- `pricing.final_price` - Итоговая цена

## Очистка

```bash
kubectl delete -f k8s/services.yaml
kubectl delete -f k8s/jaeger.yaml
```

## Скриншот

После выполнения теста добавьте скриншот из Jaeger UI в эту директорию.
