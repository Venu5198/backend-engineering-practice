--
-- PostgreSQL database dump
--

\restrict sFI3AqsRbeWiLqw2TkZuWFOL3RWF0hBh8vNXPEkuCfiCSLn5rFZwKxKByYbQgAh

-- Dumped from database version 17.12
-- Dumped by pg_dump version 17.12

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

ALTER TABLE IF EXISTS ONLY public.items DROP CONSTRAINT IF EXISTS items_pkey;
ALTER TABLE IF EXISTS public.items ALTER COLUMN id DROP DEFAULT;
DROP SEQUENCE IF EXISTS public.items_id_seq;
DROP TABLE IF EXISTS public.items;
SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: items; Type: TABLE; Schema: public; Owner: labuser
--

CREATE TABLE public.items (
    id integer NOT NULL,
    title text NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.items OWNER TO labuser;

--
-- Name: items_id_seq; Type: SEQUENCE; Schema: public; Owner: labuser
--

CREATE SEQUENCE public.items_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.items_id_seq OWNER TO labuser;

--
-- Name: items_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: labuser
--

ALTER SEQUENCE public.items_id_seq OWNED BY public.items.id;


--
-- Name: items id; Type: DEFAULT; Schema: public; Owner: labuser
--

ALTER TABLE ONLY public.items ALTER COLUMN id SET DEFAULT nextval('public.items_id_seq'::regclass);


--
-- Data for Name: items; Type: TABLE DATA; Schema: public; Owner: labuser
--

COPY public.items (id, title, created_at) FROM stdin;
1	Seed item 1: PostgreSQL volume persistence (Task 6)	2026-12-24 16:19:49.524118+00
2	Seed item 2: Logical pg_dump backup check (Task 6)	2026-12-24 16:19:49.524118+00
3	Seed item 3: Compose full-stack integration (Task 7)	2026-12-24 16:19:49.524118+00
4	Inserted via FastAPI before container removal	2026-12-24 16:19:55.436932+00
\.


--
-- Name: items_id_seq; Type: SEQUENCE SET; Schema: public; Owner: labuser
--

SELECT pg_catalog.setval('public.items_id_seq', 36, true);


--
-- Name: items items_pkey; Type: CONSTRAINT; Schema: public; Owner: labuser
--

ALTER TABLE ONLY public.items
    ADD CONSTRAINT items_pkey PRIMARY KEY (id);


--
-- PostgreSQL database dump complete
--

\unrestrict sFI3AqsRbeWiLqw2TkZuWFOL3RWF0hBh8vNXPEkuCfiCSLn5rFZwKxKByYbQgAh

