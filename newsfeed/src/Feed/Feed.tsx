import { useInfiniteQuery, type InfiniteData } from '@tanstack/react-query';
import { getPosts } from '../api/posts/posts';
import './feed.css';
import type { PostsResponse } from '../api/posts/types';
import { Post } from './Post';
import { useCallback, useRef } from 'react';

const fetchPosts = async ({ pageParam }: { pageParam: string | undefined }) => {
  const res = await getPosts({ cursor: pageParam, limit: 30 });
  return res;
};

export function Feed() {
  const { data, isPending, error, fetchNextPage, hasNextPage, isFetchingNextPage, refetch } =
    useInfiniteQuery<
      PostsResponse,
      Error,
      InfiniteData<PostsResponse, string>,
      string[],
      string | undefined
    >({
      initialPageParam: undefined,
      queryKey: ['posts'],
      queryFn: fetchPosts,
      getNextPageParam: (lastPage) => lastPage.next_cursor,
    });

  const observerRef = useRef<IntersectionObserver | null>(null);

  const lastElementRef = useCallback(
    (node: HTMLLIElement | null) => {
      if (isPending || isFetchingNextPage) return;

      if (observerRef.current) {
        observerRef.current.disconnect();
      }

      observerRef.current = new IntersectionObserver((entries) => {
        const firstEntry = entries[0];
        if (firstEntry.isIntersecting && hasNextPage) {
          fetchNextPage();
        }
      });

      if (node) {
        observerRef.current.observe(node);
      }
    },
    [fetchNextPage, isFetchingNextPage, isPending, hasNextPage],
  );

  console.error(error);

  function onLoadMore() {
    fetchNextPage();
  }

  if (isPending) return <span>Loading...</span>;
  if (error) return <span>{error.message}</span>;

  console.log(data);
  return (
    <div>
      <ul style={{ listStyle: 'none' }}>
        {data.pages.map((page, pageIndex) =>
          page.posts.map((post, postIndex) => {
            const isLast =
              pageIndex === data.pages.length - 1 && postIndex === page.posts.length - 1;
            return <Post key={post.id} ref={isLast ? lastElementRef : null} post={post} />;
          }),
        )}
      </ul>
      <button disabled={!hasNextPage} onClick={onLoadMore}>
        Load more
      </button>
    </div>
  );
}
