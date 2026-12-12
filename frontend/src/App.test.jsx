import {describe, expect, it, vi} from "vitest";
import {fireEvent, render, screen, waitFor} from "@testing-library/react";

import App from "./App.jsx";
import {login} from "./services/auth.js";
import {
    getProject,
    getProjectSettings,
    getProjects,
    getProjectAlternatives,
    getProjectMatrix,
    getWeightOptions,
    updateProjectMatrix,
    updateProjectSettings,
    calculateProject,
} from "./services/projects.js";
import {getProfile, updateProfile} from "./services/profile.js";
import {
    createCriterion,
    createEvaluation,
    deleteCriterion,
    deleteEvaluation,
    getCriterions,
    getEvaluations,
    updateCriterion,
    updateEvaluation,
} from "./services/referenceData.js";

vi.mock("./services/auth.js", () => ({
    getApiErrorMessage: (error) => error.message,
    getRegistrationOptions: vi.fn().mockResolvedValue({roles: [], companies: []}),
    login: vi.fn(),
    logout: vi.fn(),
    register: vi.fn(),
}));

vi.mock("./services/projects.js", () => ({
    createProject: vi.fn(),
    deleteProject: vi.fn(),
    getProject: vi.fn(),
    getProjectApiErrorMessage: (error) => error.message,
    getProjects: vi.fn(),
    getProjectAlternatives: vi.fn(),
    getProjectMatrix: vi.fn(),
    getProjectSettings: vi.fn(),
    getWeightOptions: vi.fn(),
    updateProjectMatrix: vi.fn(),
    updateProjectSettings: vi.fn(),
    calculateProject: vi.fn(),
    createAlternative: vi.fn(),
    addProjectAlternative: vi.fn(),
}));

vi.mock("./services/profile.js", () => ({
    getProfile: vi.fn(),
    getProfileApiErrorMessage: (error) => error.message,
    updateProfile: vi.fn(),
}));

vi.mock("./services/referenceData.js", () => ({
    createCriterion: vi.fn(),
    createEvaluation: vi.fn(),
    deleteCriterion: vi.fn(),
    deleteEvaluation: vi.fn(),
    getCriterions: vi.fn(),
    getEvaluations: vi.fn(),
    getReferenceDataErrorMessage: (error) => error.message,
    updateCriterion: vi.fn(),
    updateEvaluation: vi.fn(),
}));

describe("App routing", () => {
    it("redirects to the projects dashboard after login", async () => {
        login.mockResolvedValue({
            token: "access-token",
            user: {
                email: "analyst@example.com",
                first_name: "Анна",
                last_name: "Иванова",
                company: {id: 4, name: "North Distribution"},
            },
        });
        getProjects.mockResolvedValue([]);

        render(<App/>);

        fireEvent.change(screen.getByLabelText(/Электронная почта/), {target: {value: "analyst@example.com"}});
        fireEvent.change(screen.getByLabelText(/Пароль/), {target: {value: "safe-password"}});
        fireEvent.click(screen.getByRole("button", {name: "Войти"}));

        expect(await screen.findByRole("heading", {name: "Мои проекты"})).toBeInTheDocument();
        expect(await screen.findByText("Здесь появятся ваши проекты")).toBeInTheDocument();
        expect(getProjects).toHaveBeenCalledWith(4, "access-token");
    });

    it("opens and updates the authenticated user's profile", async () => {
        const profile = {
            id: 8,
            email: "analyst@example.com",
            first_name: "Анна",
            middle_name: "Ивановна",
            last_name: "Иванова",
            role: {id: 2, name: "Аналитик", slug: "analyst"},
            company: {id: 4, name: "North Distribution"},
        };
        login.mockResolvedValue({
            token: "access-token",
            user: profile,
        });
        getProjects.mockResolvedValue([]);
        getProfile.mockResolvedValue(profile);
        updateProfile.mockResolvedValue({...profile, first_name: "Анна-Мария"});

        render(<App/>);
        fireEvent.change(screen.getByLabelText(/Электронная почта/), {target: {value: "analyst@example.com"}});
        fireEvent.change(screen.getByLabelText(/Пароль/), {target: {value: "safe-password"}});
        fireEvent.click(screen.getByRole("button", {name: "Войти"}));
        await screen.findByRole("heading", {name: "Мои проекты"});

        fireEvent.click(screen.getByRole("link", {name: "Открыть профиль"}));
        expect(await screen.findByRole("heading", {name: "Профиль пользователя"})).toBeInTheDocument();
        expect(await screen.findByText("North Distribution")).toBeInTheDocument();
        expect(getProfile).toHaveBeenCalledWith("access-token");

        fireEvent.click(screen.getByRole("button", {name: "Редактировать профиль"}));
        fireEvent.change(screen.getByLabelText(/Имя/), {target: {value: "Анна-Мария"}});
        fireEvent.click(screen.getByRole("button", {name: "Сохранить"}));

        expect(await screen.findByText("Данные профиля сохранены.")).toBeInTheDocument();
        expect(updateProfile).toHaveBeenCalledWith({
            first_name: "Анна-Мария",
            middle_name: "Ивановна",
            last_name: "Иванова",
            email: "analyst@example.com",
        }, "access-token");
    });

    it("loads and saves project criteria settings", async () => {
        const project = {id: 12, name: "РЦ Москва"};
        const criteria = [{
            criterion_id: 3,
            name: "Стоимость земли",
            description: "Стоимость приобретения участка",
            criterion_type: "cost",
            weight_id: 7,
            weight_name: "Высокий",
        }];
        const weightOptions = [{
            id: 7,
            name: "Высокий",
            lower_value: 0.6,
            median_value: 0.8,
            upper_value: 1,
        }];
        login.mockResolvedValue({
            token: "access-token",
            user: {
                email: "analyst@example.com",
                first_name: "Анна",
                last_name: "Иванова",
                company: {id: 4, name: "North Distribution"},
            },
        });
        getProjects.mockResolvedValue([project]);
        getProject.mockResolvedValue(project);
        getProjectSettings.mockResolvedValue(criteria);
        getWeightOptions.mockResolvedValue(weightOptions);
        updateProjectSettings.mockResolvedValue({status: "success"});

        render(<App/>);
        fireEvent.change(screen.getByLabelText(/Электронная почта/), {target: {value: "analyst@example.com"}});
        fireEvent.change(screen.getByLabelText(/Пароль/), {target: {value: "safe-password"}});
        fireEvent.click(screen.getByRole("button", {name: "Войти"}));

        fireEvent.click(await screen.findByRole("link", {name: "Открыть проект"}));
        fireEvent.click(await screen.findByRole("link", {name: "Настроить критерии"}));

        expect(await screen.findByRole("heading", {name: "Критерии выбора"})).toBeInTheDocument();
        expect(screen.getByText("Стоимость земли")).toBeInTheDocument();
        expect(screen.getByText("Высокий")).toBeInTheDocument();

        fireEvent.click(screen.getByRole("button", {name: "Сохранить и перейти к оценкам"}));
        expect(await screen.findByRole("heading", {name: "РЦ Москва"})).toBeInTheDocument();
        expect(updateProjectSettings).toHaveBeenCalledWith(
            "12",
            [{criterion_id: 3, weight_id: 7, criterion_type: "cost"}],
            "access-token",
        );
    });

    it("manages criteria and linguistic evaluations from the reference-data page", async () => {
        const criterion = {
            id: 21,
            name: "Стоимость",
            description: "Стоимость участка",
            type: "cost",
        };
        const evaluation = {
            id: 31,
            name: "Средний",
            lower_value: 0.3,
            median_value: 0.5,
            upper_value: 0.7,
        };
        login.mockResolvedValue({
            token: "access-token",
            user: {
                email: "analyst@example.com",
                first_name: "Анна",
                company: {id: 4, name: "North Distribution"},
            },
        });
        getProjects.mockResolvedValue([]);
        getCriterions.mockResolvedValue([criterion]);
        getEvaluations.mockResolvedValue([evaluation]);
        createCriterion.mockResolvedValue({
            ...criterion,
            id: 22,
            name: "Новый критерий",
            description: "Тестовое описание",
        });
        updateCriterion.mockResolvedValue({...criterion, id: 22, name: "Критерий обновлён"});
        deleteCriterion.mockResolvedValue(undefined);
        createEvaluation.mockResolvedValue({
            ...evaluation,
            id: 32,
            name: "Новая оценка",
            lower_value: 0.2,
            median_value: 0.4,
            upper_value: 0.6,
        });
        updateEvaluation.mockResolvedValue({
            ...evaluation,
            id: 32,
            name: "Оценка эксперта",
            lower_value: 0.2,
            median_value: 0.4,
            upper_value: 0.8,
        });
        deleteEvaluation.mockResolvedValue(undefined);

        render(<App/>);
        fireEvent.change(screen.getByLabelText(/Электронная почта/), {target: {value: "analyst@example.com"}});
        fireEvent.change(screen.getByLabelText(/Пароль/), {target: {value: "safe-password"}});
        fireEvent.click(screen.getByRole("button", {name: "Войти"}));
        await screen.findByRole("heading", {name: "Мои проекты"});
        fireEvent.click(screen.getAllByRole("link", {name: "Критерии и оценки"})[0]);

        expect(await screen.findByRole("heading", {name: "Критерии и оценки"})).toBeInTheDocument();
        expect(screen.getByText("Стоимость участка")).toBeInTheDocument();
        fireEvent.click(screen.getByRole("button", {name: "Добавить критерий"}));
        fireEvent.change(screen.getByLabelText(/Название критерия/), {target: {value: "Новый критерий"}});
        fireEvent.change(screen.getByLabelText(/Описание/), {target: {value: "Тестовое описание"}});
        fireEvent.click(screen.getByRole("button", {name: "Сохранить"}));
        expect(await screen.findByText("Новый критерий")).toBeInTheDocument();
        expect(createCriterion).toHaveBeenCalledWith(
            {name: "Новый критерий", description: "Тестовое описание", type: "cost"},
            "access-token",
        );
        await screen.findByText("Критерий сохранён.");
        await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
        fireEvent.click(screen.getByRole("button", {name: "Редактировать критерий Новый критерий"}));
        fireEvent.change(screen.getByLabelText(/Название критерия/), {target: {value: "Критерий обновлён"}});
        fireEvent.click(screen.getByRole("button", {name: "Сохранить"}));
        await screen.findByText("Критерий сохранён.");
        await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
        expect(updateCriterion).toHaveBeenCalledWith(
            22,
            {name: "Критерий обновлён", description: "Тестовое описание", type: "cost"},
            "access-token",
        );
        fireEvent.click(screen.getByRole("button", {name: "Удалить критерий Критерий обновлён"}));
        fireEvent.click(screen.getByRole("button", {name: "Удалить", exact: true}));
        await screen.findByText("Критерий удалён.");
        await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
        expect(deleteCriterion).toHaveBeenCalledWith(22, "access-token");

        fireEvent.click(screen.getByRole("tab", {name: /Оценки/}));
        expect(await screen.findByText("(0,3, 0,5, 0,7)")).toBeInTheDocument();
        fireEvent.click(screen.getByRole("button", {name: "Добавить оценку"}));
        fireEvent.change(screen.getByLabelText(/Название оценки/), {target: {value: "Новая оценка"}});
        fireEvent.change(screen.getByLabelText(/Нижнее значение/), {target: {value: "0.2"}});
        fireEvent.change(screen.getByLabelText(/Центральное значение/), {target: {value: "0.4"}});
        fireEvent.change(screen.getByLabelText(/Верхнее значение/), {target: {value: "0.6"}});
        fireEvent.click(screen.getByRole("button", {name: "Сохранить"}));
        expect(await screen.findByText("Новая оценка")).toBeInTheDocument();
        expect(createEvaluation).toHaveBeenCalledWith(
            {name: "Новая оценка", lower_value: 0.2, median_value: 0.4, upper_value: 0.6},
            "access-token",
        );
        await screen.findByText("Оценка сохранена.");
        await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
        fireEvent.click(screen.getByRole("button", {name: "Редактировать оценку Новая оценка"}));
        fireEvent.change(screen.getByLabelText(/Верхнее значение/), {target: {value: "0.8"}});
        fireEvent.click(screen.getByRole("button", {name: "Сохранить"}));
        await screen.findByText("Оценка сохранена.");
        await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
        expect(updateEvaluation).toHaveBeenCalledWith(
            32,
            {name: "Новая оценка", lower_value: 0.2, median_value: 0.4, upper_value: 0.8},
            "access-token",
        );
        fireEvent.click(screen.getByRole("button", {name: "Удалить оценку Оценка эксперта"}));
        fireEvent.click(screen.getByRole("button", {name: "Удалить", exact: true}));
        await screen.findByText("Оценка удалена.");
        await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
        expect(deleteEvaluation).toHaveBeenCalledWith(32, "access-token");
    }, 30_000);

    it("saves the expert matrix and runs Fuzzy TOPSIS", async () => {
        const project = {id: 44, name: "РЦ Дальний Восток"};
        const alternative = {
            id: 8,
            name: "Площадка Хабаровск",
            city: "Хабаровск",
            region: "Хабаровский край",
        };
        const criterion = {
            criterion_id: 5,
            name: "Близость к трассам",
            criterion_type: "benefit",
            weight_id: 2,
            weight_name: "Высокий",
        };
        const evaluation = {
            id: 12,
            name: "Отлично",
            lower_value: 0.7,
            median_value: 0.8,
            upper_value: 0.9,
        };
        login.mockResolvedValue({
            token: "access-token",
            user: {
                email: "analyst@example.com",
                first_name: "Анна",
                company: {id: 4, name: "North Distribution"},
            },
        });
        getProjects.mockResolvedValue([project]);
        getProject.mockResolvedValue(project);
        getProjectSettings.mockResolvedValue([criterion]);
        getWeightOptions.mockResolvedValue([evaluation]);
        getProjectAlternatives.mockResolvedValue([alternative]);
        getProjectMatrix.mockResolvedValue([]);
        updateProjectMatrix.mockResolvedValue({status: "success"});
        calculateProject.mockResolvedValue([{
            alternative_id: alternative.id,
            cc_score: 1,
            rank: 1,
            d_minus: 1,
            d_plus: 0,
            run_id: 3,
        }]);

        render(<App/>);
        fireEvent.change(screen.getByLabelText(/Электронная почта/), {target: {value: "analyst@example.com"}});
        fireEvent.change(screen.getByLabelText(/Пароль/), {target: {value: "safe-password"}});
        fireEvent.click(screen.getByRole("button", {name: "Войти"}));
        fireEvent.click(await screen.findByRole("link", {name: "Открыть проект"}));
        fireEvent.click(await screen.findByRole("link", {name: "Ввести экспертные оценки"}));

        expect(await screen.findByRole("heading", {name: "Матрица экспертных оценок"})).toBeInTheDocument();
        const evaluationSelect = screen.getByRole("combobox", {
            name: "Площадка Хабаровск, Близость к трассам",
        });
        fireEvent.mouseDown(evaluationSelect);
        fireEvent.click(await screen.findByRole("option", {name: "Отлично"}));
        fireEvent.click(screen.getByRole("button", {name: "Рассчитать Fuzzy TOPSIS"}));

        expect(await screen.findByText("Результаты расчёта")).toBeInTheDocument();
        expect(await screen.findByText(/Расчёт завершён/)).toBeInTheDocument();
        expect(updateProjectMatrix).toHaveBeenCalledWith(
            "44",
            [{alternative_id: 8, criterion_id: 5, evaluation_id: 12}],
            "access-token",
        );
        expect(calculateProject).toHaveBeenCalledWith("44", "access-token");
    });
});
